# Project guidance

This is a standalone Next.js/React frontend and FastAPI/SQLModel backend starter. Replace the project description as the product takes shape; keep the engineering rules linked below.

## Read the relevant rules

These files are the canonical detailed guidance for every agent, including agents that do not automatically discover `.claude/rules/`:

- Frontend work in `web/`: [frontend conventions](.claude/rules/frontend.md).
- Backend work in `backend/`: [backend conventions](.claude/rules/backend.md).
- Reviewing changes: [review conventions](.claude/rules/review.md).
- Editing agent guidance: [writing rules](.claude/rules/writing-rules.md).

Read the applicable files before editing. Read referenced specs and handoffs completely before implementation. [Architecture](docs/architecture.md) defines the folder boundaries; [verification](docs/verification.md) explains the checks; [agent integration](docs/agent-integration.md) explains the hook wiring and its limits.

## Structure and commands

- `web/`: Next.js App Router, React, TypeScript, Tailwind, SWR, Zustand, and an Orval-generated API client.
- `backend/src/app/`: FastAPI routes, application services, repositories, API contracts, database tables, and optional ports/adapters/workers.
- `scripts/`: shared checks, contract generation, and hook implementation.
- `decisions/`: durable architecture decisions; start with its [README](decisions/README.md).

Use the root Makefile instead of inventing parallel commands. Start with `make setup`, `make dev`, and `make check`. Run `make sdk` after backend API/schema changes and include the generated contract/client changes. The full command map is in the [README](README.md).

## Code style

- Keep code self-explanatory. Do not add code comments unless the user asks; preserve existing comments unless the requested change makes them inaccurate.
- Define helper functions and subcomponents after their callers so files read from entry point to detail. Put type declarations before the functions that use them.
- Name variables and functions for the domain values they represent, rather than their type or collection role. Prefer a precise, fully qualified name over shorthand.
- Split names that hide two distinct concepts; use the exact distinction throughout fields, columns, types, and functions.
- Scan sibling files before adding a component, helper, guard, configuration table, or type. Reuse an existing equivalent. Move a shared symbol to the appropriate shared location when its second consumer appears.

## Working approach

- Check official documentation and established library conventions when an API or architectural choice is uncertain. Choose the clearest supported approach; explain meaningful tradeoffs.
- Right-size the process. Implement a small, clear task directly; write a plan when ambiguity or several dependent steps justify one.
- Preserve existing behavior unless the task authorizes changing it. Determine compatibility needs from the actual project and its consumers.
- Run the affected-side checks while working and `make check` before treating the change as ready. Fix failures; do not suppress rules or weaken checks to obtain a passing result.
- Treat hooks as assistance. Verify their activation in the actual agent host and run checks explicitly when they did not run.
- Report what changed, what was verified, and any material limitation. Do not claim a running flow works solely because static checks passed.
- Commit or push only when the user asks.

## Decisions

Check `decisions/` before changing architecture or reopening a settled choice. Supersede an accepted decision with a new ADR when changing it. Record a decision only when it is hard to reverse, surprising without context, and involves a real tradeoff. Specs describe intended work and link to ADRs rather than duplicating their rationale.
