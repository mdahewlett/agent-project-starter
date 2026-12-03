# Agent integration

## Instructions and rule discovery

`AGENTS.md` is the canonical project entry point and explicitly links the frontend, backend, review, and rule-writing files. Agents that understand only `AGENTS.md` can follow those links. `CLAUDE.md` contains `@AGENTS.md`, using Claude's documented import syntax instead of duplicating the instructions.

The scoped files in `.claude/rules/` use documented `paths` frontmatter; review guidance applies across the project. Maintain each rule once and keep written exceptions aligned with the checks.

Next.js automatic agent-file generation and upgrade reminders are disabled in `web/next.config.ts` so development startup does not introduce a second instruction file.

## One implementation, two registrations

`.claude/settings.json` registers Claude events. `.codex/hooks.json` registers Codex events. Both invoke `scripts/agent-hooks/hook.py`; neither keeps a second copied hook implementation or an absolute checkout path.

The registration bootstrap locates the script from the working directory or its ancestors. Launch the agent from the copied project or a subdirectory; it does not require an existing `.git` directory. A host must still trust and load the project configuration. Optional Playwright configuration is disabled by default and is not part of completion verification.

| Event / implementation mode      | Responsibility                                                                                                     |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `SessionStart` / `session-start` | Establish the session's file baseline.                                                                             |
| `PreToolUse` / `pre-tool`        | Guard recognized direct environment-file operations and establish tracking context.                                |
| `PostToolUse` / `post-tool`      | Track explicit file edits and parsed patch changes, with filesystem/Git fallbacks for shell edits and other tools. |
| `Stop` / `stop`                  | Determine affected areas and run the corresponding `agent-check-*` targets.                                        |

The implementation accepts common Claude/Codex event shapes, including Codex `apply_patch` commands that carry patch text rather than a `file_path`. File fingerprints and Git dirty-path information supplement explicit paths; this covers changes, deletions, configuration files, and shell edits. Changes already dirty in a Git checkout are considered conservatively rather than presumed safe.

A read-only session does not trigger formatting just because the checkout was already dirty. Once source changes or an explicit edit is observed, pending changes are checked; failures remain pending until a successful retry.

## State and completion checks

Per-session state lives under ignored `.agent-state/hooks/` and uses process locking. It is generated local state, not material to copy into another project or commit. Git adds change information when available; filesystem tracking still works before repository initialization.

Completion runs the selected area's `agent-format-*` target, then `make agent-check-fe`, `make agent-check-be`, `make agent-check-tools`, and/or `make agent-check-docs`. Formatting can change files throughout that area. The affected-side checks cover lint, formatting, types, relevant tests, and contracts; the backend path includes architecture checks. A required format/check failure blocks completion, including a repeated attempt without a fix. `make check` adds the full build/dead-code verification and remains the independent readiness/CI command.

The shared implementation requires Python 3's standard library to launch. Actual verification also requires the Node/npm and `uv` environments installed by `make setup`, plus `make`. `make hook-test` exercises event handling and checks in temporary fixtures; it does not connect to or establish activation in a running agent host.

## Environment-file guard

The pre-tool guard blocks recognized direct operations on secret-bearing `.env` files and allows example templates. This is a narrow check on supported event payloads. It is not a shell sandbox, general data-loss prevention, or protection from every possible program reading a file. Keep credentials out of tracked files and configure real access restrictions in the host/environment where needed.

## Verify the host

After copying, run `make setup` and `make hook-test`. Open the project in Claude/Codex, review any project trust request, and confirm that a harmless edit invokes the expected check at completion. If hooks are disabled or not invoked, run `make check` explicitly and inspect the host's hook/trust configuration. Do not claim integration is active from file presence alone.

Official references: [Claude imports and scoped rules](https://code.claude.com/docs/en/memory), [Claude hook configuration](https://code.claude.com/docs/en/hooks), [Codex hook configuration and trust](https://learn.chatgpt.com/docs/hooks), and [Codex AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
