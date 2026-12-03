# Verification

`make check` is the full readiness command and the command CI runs. The agent hooks run a narrower set based on the sides touched; they do not replace a full check before a change is considered ready.

## Check scope

| Area           | Checks                                                                                                                                                           |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Frontend       | ESLint and the custom JSX rules, Prettier check, TypeScript, frontend tests, generated-client consistency; the full check also runs Knip and a production build. |
| Backend        | Ruff lint/format checks, Basedpyright, Semgrep architecture rules, tests, and exported-schema consistency; the full check also runs Vulture.                     |
| Contracts      | Compare the actual FastAPI schema with `backend/openapi.json` and confirm the generated frontend client matches its source schema.                               |
| Shared tooling | Ruff lint/format checks, Basedpyright, and hook regression tests.                                                                                                |
| Guidance       | Prettier checks Markdown, agent JSON configuration, and CI YAML.                                                                                                 |

Lint, type, architecture, contract, format, and test failures are failures of the check command. Fix the cause instead of disabling a rule. Completion hooks return a blocking result when their required checks fail; the full check and CI independently return nonzero.

`make fe-format` and `make be-format` write formatting changes. The `*-format-check`, lint, and full verification targets are intended to inspect rather than repair. Run `make sdk` intentionally when the API contract changes, inspect its diff, and rerun verification.

Completion hooks first run `agent-format-*` for each affected area, then its `agent-check-*` target. Formatting applies to the affected area, not only individual edited files; inspect the resulting diff. A required formatter failure also blocks completion.

## What architecture checks establish

The backend's `backend/.semgrep.yml` restricts service imports of adapters, listed vendor/HTTP clients, and transport/ORM concerns. It also restricts function-level imports outside the explicit `core/container.py` exception. Regression tests exercise violations and allowed boundaries.

These rules enforce a selected set of import boundaries. They do not prove that every query, business decision, transaction, or worker is in the right place. Review the [backend rules](../.claude/rules/backend.md) and actual call sites as well. Add a specific rule and a meaningful regression case when a recurring violation is mechanically detectable.

Frontend ESLint checks mechanical JSX structure. It does not establish state ownership, cache lifetime, visual quality, accessibility of an entire flow, or whether a shared abstraction is appropriate; apply the [frontend](../.claude/rules/frontend.md) and [review](../.claude/rules/review.md) rules.

## Verification evidence

Use the relevant checks while implementing and run `make check` before delivery. Inspect changed UI in a running browser at relevant viewport sizes and exercise the changed behavior. Report which checks and flows passed, along with any check that could not run and the concrete reason.

`make hook-test` tests the local implementation using representative event payloads and temporary projects. Verify one real agent session separately: confirm that hooks loaded, perform a harmless edit, and inspect whether the expected completion checks ran. Trust prompts and managed restrictions belong to the host; the starter does not enable or bypass them.

## Starter validation

Verified on 2026-12-03 with Node 24.23.0 and Python 3.11.14 on macOS:

- The full `make check` passed in the source folder and in a clean copy whose path contains spaces, before Git initialization.
- All 35 tests passed: 18 hook regressions, 5 backend tests, and 12 frontend tests.
- Formatting, lint, types, Semgrep, dead-code checks, schema/client freshness, and both production builds passed.
- Live HTTP requests to the backend health endpoint, the frontend API proxy, and the frontend page succeeded.
- Development startup preserved the canonical instruction files without generating another AGENTS.md.

The registrations were exercised with representative Claude/Codex payloads. Activation and trust in a real agent host remain per-project setup steps.
