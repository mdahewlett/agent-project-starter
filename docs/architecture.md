# Project structure

The starter keeps transport, business operations, persistence, and external providers distinct. Create an optional layer when a feature requires it; a small health endpoint can remain a route.

```text
.
├── AGENTS.md                      Canonical agent entry point
├── CLAUDE.md                      Imports AGENTS.md
├── .claude/rules/                 Detailed scoped engineering rules
├── .claude/settings.json          Claude hook registration
├── .codex/hooks.json              Codex hook registration
├── scripts/agent-hooks/           One shared hook implementation
├── scripts/                      Contract and verification tooling
├── web/
│   ├── app/                      Next.js App Router
│   ├── components/               UI components as features grow
│   ├── hooks/                    React orchestration as needed
│   ├── stores/                   Client state and preferences as needed
│   ├── lib/api/                  Generated Orval client and fetch boundary
│   └── orval.config.ts
├── backend/
│   ├── openapi.json              Exported contract for generation/checks
│   └── src/app/
│       ├── api/                  FastAPI routers
│       ├── services/             Business operations, when needed
│       ├── repositories/         Database access, when needed
│       ├── models/               API request/response contracts
│       ├── db/tables/            SQLModel persistence entities, when needed
│       ├── core/                 Configuration, errors, dependencies
│       │   ├── ports/            External capability interfaces, when needed
│       │   └── container.py      Provider selection, when needed
│       ├── adapters/             Port implementations, when needed
│       └── workers/              Background jobs, when needed
├── decisions/                    New-project ADRs and template
└── docs/                         Architecture, integration, verification, provenance
```

Some feature directories above contain only a package marker and a destination for future code. The backend starter does not require a database, authentication provider, vendor SDK, or job queue to run its health endpoint.

## Frontend boundaries

React components render view models. Hooks coordinate state and I/O. Zustand owns client state through pure transitions; SWR owns server state. Orval generates the typed API hooks from the exported backend schema. Keep the fetch boundary small and fix inaccurate contracts upstream.

## Backend boundaries

Routes parse requests and shape HTTP responses. Services make business decisions using repositories and ports. Repositories access SQLModel entities in `db/tables/`; `models/` defines the external API contract. Raise domain/application errors below the HTTP boundary and translate them at that boundary.

External provider selection belongs in `core/container.py`, and implementations belong in `adapters/`. Use ports when a capability boundary warrants one. Ordinary local helpers do not need a provider interface. Keep deliberate heavy/optional imports confined to the container exception.

## Contract workflow

Change a route or API contract, run `make sdk`, inspect the exported schema and generated client diff, then run `make check`. Generation uses a locally exported schema rather than a running production endpoint. Do not edit generated client code by hand.

The detailed [frontend](../.claude/rules/frontend.md) and [backend](../.claude/rules/backend.md) rules specify the extraction thresholds, ownership rules, and exceptions. The [verification guide](verification.md) identifies which boundaries are checked automatically.
