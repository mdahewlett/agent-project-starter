# Provenance and changes

This starter adapts the bespoke engineering guidance from the local Toneapp repository. It retains the depth of the source's frontend, backend, review, and rule-writing files, then supplies a small runnable application and portable check/hook wiring.

## Retained

- Generated API hooks, typed constants/routes, component file organization, explicit extraction thresholds, clean JSX, hook/state ownership, cache lifetime, and centralized display formatting.
- Layer responsibilities, repository contracts, consumer-owned ports, provider adapters, dependency wiring, deliberate lazy imports, explicit API output models, enums/nullability, and helper extraction thresholds.
- Review checks for duplicate shapes, call-site evidence, unreachable guards, symbol placement, import aggregation, and frontend/backend contract workarounds.
- A concise agent entry point, scoped rules, durable ADRs, Make targets, lint/type checks, architecture checks, and completion-time verification.

## Corrected and made portable

- `AGENTS.md` explicitly links every detailed rule file; `CLAUDE.md` imports it instead of keeping a divergent copy.
- Rule frontmatter uses documented `paths` rather than the source's `globs` field.
- Bare API fetchers are no longer presented as valid Zustand store actions. Stores are state-only; hooks or service modules own I/O.
- Database tables live in `db/tables/`; API request/response contracts live in `models/`. Import exceptions and error boundaries are stated consistently.
- Claude and Codex registrations call one relocatable hook implementation. Session state is isolated under `.agent-state/`; file-change detection includes patch/shell edits and deletions rather than depending solely on an editor's `file_path` field.
- Lint, type, architecture, contract, and relevant test failures block successful completion checks. CI runs the full check command independently of the agent host.

## Left behind

- Product copy, tone-training/recording models, ML rules/dependencies, existing production/deployment details, proprietary feature decisions, and historical handoffs.
- Supabase, Redis/RQ, Railway, model/audio tooling, external provider credentials, and assumptions that every new project is pre-release or can ignore backward compatibility.
- The installed shadcn skill and its agent aliases. The starter uses Tailwind without requiring a UI component library.
- Local memories, worktrees, screenshots, generated hook state, machine-specific paths, and local agent settings.

## Official integration references

The integration files are based on the official [Codex hooks documentation](https://learn.chatgpt.com/docs/hooks), [Codex AGENTS.md guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Claude Code hooks reference](https://code.claude.com/docs/en/hooks), and [Claude Code memory/import/path-rule documentation](https://code.claude.com/docs/en/memory).

Host versions, project trust, managed settings, and user preferences can change whether hooks load or run. The files and local hook tests establish the implementation; verify activation in the actual Claude/Codex session before relying on completion hooks.
