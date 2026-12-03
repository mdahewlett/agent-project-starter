import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

STARTER = Path(__file__).resolve().parents[1]


class HookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="portable starter with spaces ")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.script = self.root / "scripts/agent-hooks/hook.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(STARTER / "scripts/agent-hooks/hook.py", self.script)
        for name, content in {
            "web/app/page.tsx": "export const page = 'ready'\n",
            "backend/src/app/main.py": "status = 'ready'\n",
            "docs/architecture.md": "# Architecture\n",
        }.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        groups = ("fe", "be", "tools", "docs")
        targets = [f"agent-{step}-{group}" for step in ("format", "check") for group in groups]
        self.makefile = ".PHONY: " + " ".join(targets) + "\n" + " ".join(targets) + ":\n"
        self.makefile += "\t@mkdir -p .agent-state\n"
        self.makefile += "\t@printf '%s\\n' '$@' >> .agent-state/executed\n"
        self.makefile += "\t@test ! -f .agent-state/fail-$@\n"
        (self.root / "Makefile").write_text(self.makefile)

    def event(self, action: str, session: str = "test", **fields: Any) -> dict[str, Any]:
        payload = {"session_id": session, "cwd": str(self.root), **fields}
        result = subprocess.run(
            [sys.executable, str(self.script), action],
            check=False,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            cwd=self.root,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def executed(self) -> list[str]:
        path = self.root / ".agent-state/executed"
        return path.read_text().splitlines() if path.exists() else []

    def mark_failure(self, target: str) -> Path:
        path = self.root / ".agent-state" / f"fail-{target}"
        path.parent.mkdir(exist_ok=True)
        path.touch()
        return path

    def test_claude_edit_runs_checks_and_consumes_only_successful_work(self) -> None:
        self.event("session-start")
        self.event(
            "post-tool",
            tool_name="Edit",
            tool_input={"file_path": str(self.root / "web/app/page.tsx")},
        )
        self.assertEqual(self.event("stop"), {})
        self.assertEqual(self.executed(), ["agent-format-fe", "agent-check-fe"])
        self.assertEqual(self.event("stop"), {})
        self.assertEqual(len(self.executed()), 2)

    def test_codex_patch_tracks_multiple_files_deletion_and_move(self) -> None:
        self.event("session-start")
        patch = (
            "*** Begin Patch\n"
            "*** Update File: web/app/page.tsx\n@@\n"
            "*** Delete File: backend/src/app/deleted.py\n"
            "*** Add File: web/app/old.tsx\n"
            "*** Move to: docs/new.md\n"
            "*** End Patch\n"
        )
        self.event("post-tool", tool_name="apply_patch", tool_input={"command": patch})
        self.event("stop")
        self.assertEqual(
            self.executed(),
            [
                "agent-format-be",
                "agent-format-docs",
                "agent-format-fe",
                "agent-check-be",
                "agent-check-docs",
                "agent-check-fe",
            ],
        )

    def test_shell_edits_and_json_changes_are_detected_without_path_fields(
        self,
    ) -> None:
        self.event("session-start")
        (self.root / "web/package.json").write_text('{"private":true}\n')
        (self.root / "backend/src/app/main.py").unlink()
        self.event("post-tool", tool_name="Bash", tool_input={"command": "external file edits"})
        self.event("stop")
        self.assertIn("agent-check-fe", self.executed())
        self.assertIn("agent-check-be", self.executed())

    def test_stop_detects_unreported_edits(self) -> None:
        self.event("session-start")
        (self.root / "web/app/page.tsx").write_text("export const page = 'changed'\n")
        self.event("stop")
        self.assertIn("agent-check-fe", self.executed())

    def test_reads_do_not_trigger_quality_checks(self) -> None:
        self.event("session-start")
        self.event(
            "post-tool",
            tool_name="Read",
            tool_input={"file_path": str(self.root / "web/app/page.tsx")},
        )
        self.event("stop")
        self.assertEqual(self.executed(), [])

    def test_failures_keep_blocking_until_fixed_including_active_stop(self) -> None:
        self.event("session-start")
        failure = self.mark_failure("agent-check-fe")
        self.event("post-tool", tool_name="Write", tool_input={"filePath": "web/app/page.tsx"})
        self.assertEqual(self.event("stop")["decision"], "block")
        self.assertEqual(self.event("stop", stop_hook_active=True)["decision"], "block")
        failure.unlink()
        self.assertEqual(self.event("stop", stop_hook_active=True), {})
        self.assertEqual(self.executed().count("agent-check-fe"), 3)

    def test_formatter_failures_are_blocking(self) -> None:
        self.event("session-start")
        self.mark_failure("agent-format-fe")
        self.event("post-tool", tool_name="Edit", tool_input={"file_path": "web/app/page.tsx"})
        result = self.event("stop")
        self.assertEqual(result["decision"], "block")
        self.assertNotIn("agent-check-fe", self.executed())

    def test_session_state_is_isolated_and_optional_transcript_fields_do_not_split_it(
        self,
    ) -> None:
        self.event("session-start", session="one", transcript_path="/tmp/one.jsonl")
        self.event("session-start", session="two")
        self.event(
            "post-tool",
            session="one",
            tool_name="Edit",
            tool_input={"file_path": "web/app/page.tsx"},
        )
        self.event(
            "post-tool",
            session="two",
            tool_name="Edit",
            tool_input={"file_path": "backend/src/app/main.py"},
        )
        self.event("stop", session="one")
        self.assertEqual(self.executed(), ["agent-format-fe", "agent-check-fe"])
        self.event("stop", session="two")
        self.assertEqual(self.executed()[-2:], ["agent-format-be", "agent-check-be"])

    def test_environment_guard_accepts_examples_and_blocks_patch_renames(self) -> None:
        for name in (".env", "backend/.env.local"):
            result = self.event("pre-tool", tool_input={"file_path": name})
            self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")
        patch = "*** Update File: .env.example\n*** Move to: .env.production\n"
        result = self.event("pre-tool", tool_name="apply_patch", tool_input={"command": patch})
        self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")
        result = self.event("pre-tool", tool_input={"file_path": "backend/.env.production.example"})
        self.assertEqual(result, {})

    def test_config_only_change_triggers_tools_and_source_checks(self) -> None:
        self.event("session-start")
        (self.root / "Makefile").write_text(self.makefile + "\n")
        self.event("stop")
        for group in ("fe", "be", "tools"):
            self.assertIn(f"agent-check-{group}", self.executed())

    def test_caches_and_actual_env_files_are_excluded_from_fingerprints(self) -> None:
        self.event("session-start")
        (self.root / "web/node_modules").mkdir()
        (self.root / "web/node_modules/package.json").write_text("{}")
        (self.root / ".env").write_text("EXAMPLE_TEST_VALUE=ignored\n")
        (self.root / "web/cache.tsbuildinfo").write_text("{}")
        self.event("stop")
        self.assertEqual(self.executed(), [])

    def test_copy_relocation_and_both_host_configurations_work_without_git(
        self,
    ) -> None:
        for name in (".claude/settings.json", ".codex/hooks.json"):
            config = json.loads((STARTER / name).read_text())
            start = config["hooks"]["SessionStart"][0]["hooks"][0]["command"]
            stop = config["hooks"]["Stop"][0]["hooks"][0]["command"]
            payload = {"session_id": name, "cwd": str(self.root / "web")}
            result = subprocess.run(
                start,
                shell=True,
                check=False,
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                cwd=self.root / "web",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {})
            result = subprocess.run(
                stop,
                shell=True,
                check=False,
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                cwd=self.root / "web",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {})

    def test_first_stop_without_any_prior_event_runs_checks(self) -> None:
        self.assertEqual(self.event("stop"), {})
        self.assertIn("agent-check-fe", self.executed())
        self.assertIn("agent-check-be", self.executed())

    def test_preexisting_git_changes_are_not_silently_skipped(self) -> None:
        commands = [
            ["git", "init", "-q"],
            ["git", "add", "."],
            [
                "git",
                "-c",
                "user.name=Starter Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "-qm",
                "Fixture",
            ],
        ]
        for command in commands:
            subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        (self.root / "web/app/page.tsx").write_text("export const page = 'dirty'\n")
        self.event("session-start")
        self.event("post-tool", tool_name="Edit", tool_input={"file_path": "web/app/page.tsx"})
        self.event("stop")
        self.assertIn("agent-check-fe", self.executed())

    def test_a_read_only_session_does_not_format_preexisting_git_changes(self) -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, capture_output=True)
        self.event("session-start")
        self.event("post-tool", tool_name="Read", tool_input={"file_path": "web/app/page.tsx"})
        self.event("stop")
        self.assertEqual(self.executed(), [])

    def test_failed_checks_preserve_new_changes_in_another_area(self) -> None:
        command = (
            "\t@if [ '$@' = agent-check-fe ] && [ ! -f .agent-state/changed-once ]; then "
            "echo changed > backend/new.py; touch .agent-state/changed-once; exit 1; fi\n"
        )
        (self.root / "Makefile").write_text(self.makefile + command)
        self.event("session-start")
        self.event("post-tool", tool_name="Edit", tool_input={"file_path": "web/app/page.tsx"})
        self.assertEqual(self.event("stop")["decision"], "block")
        self.assertEqual(self.event("stop", stop_hook_active=True), {})
        self.assertIn("agent-check-be", self.executed())

    def test_environment_guard_checks_both_symlink_name_and_destination(self) -> None:
        destination = self.root / "settings.txt"
        destination.write_text("test fixture\n")
        (self.root / ".env").symlink_to(destination)
        result = self.event("pre-tool", tool_input={"file_path": ".env"})
        self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")
        actual_env = self.root / ".env.production"
        actual_env.write_text("EXAMPLE_TEST_VALUE=protected\n")
        (self.root / "settings-link.txt").symlink_to(actual_env)
        result = self.event("pre-tool", tool_input={"file_path": "settings-link.txt"})
        self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_edits_during_checks_remain_pending(self) -> None:
        self.event("session-start")
        makefile = (self.root / "Makefile").read_text()
        makefile += "\t@if [ '$@' = agent-check-fe ]; then echo changed > backend/new.py; fi\n"
        (self.root / "Makefile").write_text(makefile)
        result = self.event("stop")
        self.assertEqual(result["decision"], "block")
        self.assertIn("changed", result["reason"].lower())


if __name__ == "__main__":
    unittest.main()
