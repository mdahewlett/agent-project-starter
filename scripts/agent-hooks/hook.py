from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRECTORIES = {
    ".agent-state",
    ".git",
    ".next",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    "coverage",
    "htmlcov",
    ".worktrees",
    ".playwright-mcp",
}
SOURCE_SUFFIXES = {
    ".py",
    ".pyi",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".css",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".md",
    ".mdc",
    ".html",
    ".lock",
    ".ini",
    ".mako",
    ".txt",
    ".sh",
}
ROOT_NAMES = {
    "Makefile",
    ".gitignore",
    ".prettierignore",
    ".prettierrc",
    ".npmrc",
    ".python-version",
    ".node-version",
    ".nvmrc",
    ".editorconfig",
}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise TypeError("Hook input must be a JSON object")
        action = sys.argv[1]
        result = handle(action, payload, ROOT)
        print(json.dumps(result))
        return 0
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        OSError,
        subprocess.SubprocessError,
    ) as error:
        print(
            f"Agent hook failed: {error}. Run make check before declaring completion.",
            file=sys.stderr,
        )
        return 2


def handle(action: str, payload: dict[str, Any], root: Path) -> dict[str, Any]:
    if action not in {"pre-tool", "post-tool", "session-start", "stop"}:
        raise ValueError(f"Unknown hook action: {action}")
    paths = event_paths(payload, root)
    if action == "pre-tool":
        protected = sorted(path for path in paths if is_secret(Path(path)))
        if protected:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "Use .env.example files instead of actual .env files.",
                }
            }
    state_directory = root / ".agent-state" / "hooks"
    key = session_key(payload)
    with locked(state_directory / f"{key}.lock"):
        state_path = state_directory / f"{key}.json"
        current = snapshot(root)
        existing = read_state(state_path)
        state = existing or {
            "snapshot": current,
            "pending": git_dirty_paths(root),
            "observed_changes": False,
        }
        previous = state.get("snapshot", {})
        pending = set(state.get("pending", []))
        changes = changed_paths(previous, current)
        pending.update(changes)
        if changes:
            state["observed_changes"] = True
        if action == "post-tool":
            tool = str(payload.get("tool_name", "")).lower()
            if re.search(r"edit|write|patch|delete|move", tool):
                explicit = relative_paths(paths, root)
                pending.update(explicit)
                if explicit:
                    state["observed_changes"] = True
            if existing is None and tool not in {"read", "glob", "grep"}:
                pending.update(current)
                state["observed_changes"] = True
        state["snapshot"] = current
        state["pending"] = sorted(pending)
        if action == "stop":
            if existing is None:
                state["pending"] = sorted(set(current) | pending)
                state["observed_changes"] = True
            result = stop_checks(payload, state, root, state_directory / f"{key}.log")
        else:
            result = {}
        write_state(state_path, state)
        return result


def stop_checks(payload: dict[str, Any], state: dict[str, Any], root: Path, log_path: Path) -> dict[str, Any]:
    if not state.get("observed_changes"):
        return {}
    pending = set(state.get("pending", []))
    groups = affected_groups(pending)
    if not groups:
        state["pending"] = []
        return {}
    with locked(root / ".agent-state" / "checks.lock"):
        before = snapshot(root)
        pending.update(changed_paths(state["snapshot"], before))
        state["pending"] = sorted(pending)
        groups = affected_groups(pending)
        log: list[str] = []
        for group in groups:
            result = run_target(root, f"agent-format-{group}")
            log.append(result[1])
            if result[0] != 0:
                return failed(state, root, log_path, log)
        checked = snapshot(root)
        new_paths = changed_paths(before, checked)
        if set(affected_groups(new_paths)) - set(groups):
            state["snapshot"] = checked
            state["pending"] = sorted(pending | new_paths)
            return {
                "decision": "block",
                "reason": "Files in another area changed during formatting. Run quality checks again.",
            }
        for group in groups:
            result = run_target(root, f"agent-check-{group}")
            log.append(result[1])
            if result[0] != 0:
                return failed(state, root, log_path, log)
        after = snapshot(root)
        if after != checked:
            state["snapshot"] = after
            state["pending"] = sorted(pending | changed_paths(checked, after))
            return {
                "decision": "block",
                "reason": "Source files changed while quality checks were running. Run the checks again.",
            }
        log_path.write_text("\n".join(log), encoding="utf-8")
        state["snapshot"] = after
        state["pending"] = []
        state["observed_changes"] = False
        return {}


def failed(state: dict[str, Any], root: Path, log_path: Path, log: list[str]) -> dict[str, Any]:
    output = "\n".join(log)
    log_path.write_text(output, encoding="utf-8")
    current = snapshot(root)
    state["pending"] = sorted(set(state["pending"]) | changed_paths(state["snapshot"], current))
    state["snapshot"] = current
    return {
        "decision": "block",
        "reason": (
            f"Quality checks failed. Fix the failure before stopping. Full log: "
            f"{log_path.relative_to(root)}\n{output[-5000:]}"
        ),
    }


def run_target(root: Path, target: str) -> tuple[int, str]:
    try:
        result = subprocess.run(
            ["make", "--no-print-directory", target],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=300,
            env={**os.environ, "NEXT_TELEMETRY_DISABLED": "1"},
        )
        return result.returncode, f"$ make {target}\n{result.stdout}{result.stderr}"
    except subprocess.TimeoutExpired:
        return 1, f"$ make {target}\nTimed out after 300 seconds."
    except FileNotFoundError:
        return 1, "make is unavailable. Install prerequisites and run make setup."


def affected_groups(paths: set[str]) -> list[str]:
    groups: set[str] = set()
    for path in paths:
        if path.startswith("web/"):
            groups.add("fe")
        elif path.startswith("backend/"):
            groups.add("be")
            if path == "backend/openapi.json":
                groups.add("fe")
        elif path.endswith(".md") and not path.startswith(("scripts/", "tests/")):
            groups.add("docs")
        elif path.startswith((".claude/", ".codex/", ".github/", "scripts/", "tests/")):
            groups.add("tools")
            if path.startswith((".claude/", ".codex/", ".github/")):
                groups.add("docs")
        elif path in {"Makefile", ".node-version", ".nvmrc", "pyrightconfig.json"}:
            groups.update({"fe", "be", "tools"})
    return sorted(groups)


def event_paths(payload: dict[str, Any], root: Path) -> list[str]:
    cwd = Path(str(payload.get("cwd") or root)).resolve()
    values: list[str] = []
    tool_input = payload.get("tool_input")
    tool_response = payload.get("tool_response")
    for item in (tool_input, tool_response):
        if isinstance(item, dict):
            for name in ("file_path", "filePath", "path"):
                value = item.get(name)
                if isinstance(value, str) and value:
                    values.append(value)
    command = tool_input.get("command", "") if isinstance(tool_input, dict) else tool_input
    if isinstance(command, str):
        values.extend(
            re.findall(
                r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$",
                command,
                re.MULTILINE,
            )
        )
    paths: set[str] = set()
    for value in values:
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = cwd / path
        paths.add(os.path.abspath(path))
        paths.add(str(path.resolve()))
    return sorted(paths)


def relative_paths(paths: list[str], root: Path) -> set[str]:
    result: set[str] = set()
    for path in paths:
        try:
            relative = Path(path).relative_to(root)
        except ValueError:
            continue
        if relevant(relative):
            result.add(relative.as_posix())
    return result


def snapshot(root: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for directory, directories, names in os.walk(root, followlinks=False):
        directories[:] = [
            name
            for name in directories
            if name not in SKIP_DIRECTORIES
            and not name.endswith(".egg-info")
            and not (Path(directory) / name).is_symlink()
        ]
        for name in names:
            path = Path(directory) / name
            relative = path.relative_to(root)
            if not relevant(relative) or path.is_symlink():
                continue
            try:
                files[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
            except FileNotFoundError:
                continue
    return files


def relevant(path: Path) -> bool:
    return (
        not is_secret(path)
        and not any(part in SKIP_DIRECTORIES for part in path.parts)
        and not path.name.endswith(".tsbuildinfo")
        and (
            path.suffix in SOURCE_SUFFIXES
            or path.name in ROOT_NAMES
            or (path.name.startswith(".env.") and path.name.endswith(".example"))
        )
    )


def is_secret(path: Path) -> bool:
    name = path.name
    return (name == ".env" or name.startswith(".env.")) and not name.endswith(".example")


def changed_paths(before: dict[str, str], after: dict[str, str]) -> set[str]:
    return {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}


def git_dirty_paths(root: Path) -> list[str]:
    try:
        location = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        if Path(location).resolve() != root.resolve():
            return []
        result = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return []
    entries = iter(result.stdout.split("\0"))
    paths: list[str] = []
    for entry in entries:
        if len(entry) < 4:
            continue
        path = entry[3:]
        if relevant(Path(path)):
            paths.append(path)
        if "R" in entry[:2] or "C" in entry[:2]:
            original = next(entries, "")
            if original and relevant(Path(original)):
                paths.append(original)
    return paths


def session_key(payload: dict[str, Any]) -> str:
    identity = [
        str(payload.get("session_id") or "local"),
        str(payload.get("agent_id") or ""),
    ]
    return hashlib.sha256("\0".join(identity).encode()).hexdigest()[:24]


@contextlib.contextmanager
def locked(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def read_state(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"Invalid hook state in {path}")
    return value


def write_state(path: Path, state: dict[str, Any]) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.stem, suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(state, stream, sort_keys=True)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


if __name__ == "__main__":
    raise SystemExit(main())
