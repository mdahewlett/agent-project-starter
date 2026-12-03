# Agent project starter

A portable frontend/backend project with detailed agent rules, shared Claude/Codex hooks, typed API generation, and checks that run locally and in CI. It adapts Toneapp's engineering guidance without its product, deployment, recording, or ML dependencies.

The runnable example is deliberately small: a Next.js frontend and a typed FastAPI health endpoint. Optional architecture layers have a home without requiring a database, auth provider, job queue, or external SDK to start.

## Start a new project

Use macOS, Linux, or WSL with Node.js 24.15+ (24.x LTS), Python 3.11+, `uv`, and `make`. Git is needed for repository/CI workflows; copying and the hook filesystem fallback work before `git init`.

Create a repository with [Use this template](https://github.com/mdahewlett/agent-project-starter/generate), then clone your new repository. Replace the placeholders below:

```sh
git clone https://github.com/YOUR-USERNAME/YOUR-PROJECT.git
cd YOUR-PROJECT
make setup
make check
make dev
```

To try the starter directly, clone `https://github.com/mdahewlett/agent-project-starter.git` and run the same Make commands from its directory.

You can also copy a downloaded ZIP or standalone source export. Include hidden files:

```sh
mkdir -p my-project
cp -R /path/to/exported-starter/. my-project/
cd my-project
make setup
make check
make dev
```

Open [the frontend](http://localhost:3000) and [the API docs](http://localhost:8000/docs). The health endpoint is [GET /api/health](http://localhost:8000/api/health).

The supplied defaults require no credentials. To override defaults, copy `web/.env.example` to `web/.env.local` and/or `backend/.env.example` to `backend/.env`, then edit the local copies. Do not copy secrets from the source project.

The copy flow above assumes an export without `.git`. If your local source is a Git clone, export its tracked files instead of copying its Git history or generated/local files:

```sh
mkdir -p my-project
git -C /path/to/agent-project-starter archive HEAD | tar -x -C my-project
```

A GitHub clone already contains a Git repository. For a ZIP/exported copy, initialize your new project when ready:

```sh
git init
git add .
git commit -m "Initialize project"
```

Rename the application/package metadata and replace the opening project description in [AGENTS.md](AGENTS.md) as the product becomes defined.

## What travels with it

| Concern                    | Files                                                                               |
| -------------------------- | ----------------------------------------------------------------------------------- |
| Agent instructions         | `AGENTS.md`, `CLAUDE.md`, `.claude/rules/`                                          |
| Claude integration         | `.claude/settings.json`                                                             |
| Codex integration          | `.codex/hooks.json`, optional configuration in `.codex/`                            |
| One shared hook runtime    | `scripts/agent-hooks/`, with ignored per-session state in `.agent-state/`           |
| Frontend                   | `web/`, including lint/type/test configuration and Orval client generation          |
| Backend                    | `backend/`, including SQLModel layout, schema export, architecture rules, and tests |
| Repeatable commands and CI | `Makefile`, scripts, dependency lockfiles, `.github/workflows/`                     |
| Durable guidance           | `decisions/` and `docs/`                                                            |

Keep the lockfiles and hidden configuration when copying. Leave generated dependency/build directories and `.agent-state/` behind when making a new distributable copy.

## Commands

| Command                                            | Purpose                                                                 |
| -------------------------------------------------- | ----------------------------------------------------------------------- |
| `make setup`                                       | Install the locked frontend/backend dependencies.                       |
| `make dev`                                         | Start the local frontend and backend.                                   |
| `make sdk`                                         | Export OpenAPI and regenerate the typed frontend client.                |
| `make check`                                       | Run the full verification suite, including builds and dead-code checks. |
| `make fe-lint` / `make be-lint`                    | Check lint rules without applying fixes.                                |
| `make fe-format` / `make be-format`                | Apply formatting.                                                       |
| `make fe-format-check` / `make be-format-check`    | Check formatting without writing.                                       |
| `make fe-typecheck` / `make be-typecheck`          | Typecheck the affected project.                                         |
| `make fe-test` / `make be-test`                    | Run the project's behavior and tooling tests.                           |
| `make fe-deadcode` / `make be-deadcode`            | Check unused code with Knip or Vulture.                                 |
| `make architecture` / `make be-semgrep`            | Check the backend layer/import rules.                                   |
| `make fe-build` / `make be-build`                  | Build the frontend and backend distribution.                            |
| `make contracts`                                   | Verify schema and generated-client consistency.                         |
| `make hook-test`                                   | Test hook parsing, file detection, isolation, and completion behavior.  |
| `make agent-check-fe` / `make agent-check-be`      | Run the frontend/backend checks used by completion hooks.               |
| `make agent-check-tools` / `make agent-check-docs` | Verify changes to shared tooling or guidance.                           |

The Makefile is the executable command reference. See [verification](docs/verification.md) for check scope and [architecture](docs/architecture.md) for the folder boundaries.

## Agent activation

Every agent starts from [AGENTS.md](AGENTS.md), which links to the detailed rules. Claude's `CLAUDE.md` imports that same file; there is one copy to maintain.

The supplied Claude and Codex registrations call the same relocatable Python hook runtime. The host must trust/load the project configuration; managed settings and local preferences can disable hooks. Run `make hook-test`, then confirm activation in the actual agent session. A passing local test does not establish that an agent host invoked the hooks.

See [agent integration](docs/agent-integration.md) for events, completion checks, state, and environment-file guard limits. See [provenance](docs/provenance.md) for the source material, intentional corrections, and official integration references.
