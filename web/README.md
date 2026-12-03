# Frontend

Next.js App Router, React, strict TypeScript, Tailwind CSS, SWR, and Zustand.
Use Node.js 24 LTS as pinned by the repository. Install locked dependencies with
`npm ci`; use root Make targets for normal development.

The neutral home page makes no initial API request. Its connection button uses
the generated health hook; the compact-view preference demonstrates client-only
state. Replace these examples with your product's first feature.

## Commands

| Script                 | Purpose                                                      |
| ---------------------- | ------------------------------------------------------------ |
| `npm run dev`          | Start Next on localhost:3000                                 |
| `npm run format`       | Format all owned frontend files                              |
| `npm run format:check` | Check formatting without writing                             |
| `npm run lint`         | Run Next/React/TypeScript and clean-JSX rules; warnings fail |
| `npm run typecheck`    | Check strict TypeScript                                      |
| `npm test`             | Run isolated transport and UI behavior tests once            |
| `npm run deadcode`     | Check unused code and dependencies                           |
| `npm run build`        | Produce the standalone production build                      |
| `npm run api:generate` | Generate the client from `../backend/openapi.json`           |
| `npm run api:check`    | Verify generated client freshness without changing it        |

## API boundary

Orval generates tagged SWR hooks, typed response models, and cache-key helpers in
`lib/api/generated/` and `lib/api/model/`. These directories are committed outputs.
Change the backend contract, export its OpenAPI schema, then regenerate; never
patch generated files. Generation and freshness checks need no running server.

`lib/api/client.ts` is the shared transport. It preserves response status and
headers, decodes JSON or binary bodies, throws `ApiError` for unexpected HTTP
failures, and allows explicitly tolerated statuses to reach a typed UI flow.
Generated types describe the contract; they do not validate arbitrary JSON at
runtime. Add a schema validator if your product accepts untrusted remote APIs.

Browser requests use same-origin `/api` URLs. Next proxies those requests to
`BACKEND_API_URL`, defaulting to `http://127.0.0.1:8000`. Set this server-side
variable before starting or building Next if the backend runs elsewhere. No
credentials, authentication provider, or external account is configured.

## Quality boundaries

Tests exercise observable UI interactions and transport outcomes using mocked
fetch responses. Each UI test has an isolated SWR cache and resets local state.
They require no network or backend process. Add browser tests for future flows
that depend on real navigation, media, or browser layout.

Formatting covers the entire frontend. Generated output and the lockfile are
owned by their generators. ESLint and Knip skip generated API files, while
TypeScript still checks the generated contracts and their consumers. No blanket
component-directory or dependency exception is configured.
