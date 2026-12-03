---
paths:
  - 'backend/**'
---

# Backend conventions

## Separation of concerns

Code lives in `backend/src/app/`. Requests flow from `api/` through `services/` and `repositories/` to SQLModel tables in `db/tables/`. API contracts live separately in `models/`. `core/` owns cross-cutting infrastructure; `core/ports/` and `adapters/<capability>/` describe optional external capabilities, selected in `core/container.py`. Create layers when the feature needs them rather than filling every directory with placeholder abstractions.

- **Dependencies:** resolve authentication and inject services, request/form models, and infrastructure. Put wiring in `core/dependencies.py` and provider construction in `core/container.py`.
- **Routes (`api/`):** parse a request, call one application service operation, and shape the response. A self-contained health endpoint does not require artificial service/repository layers.
- **Services:** own business decisions and orchestration. Do not execute SQL, construct HTTP responses, raise FastAPI HTTP exceptions, or import concrete adapters/vendor clients. Use repositories and capability ports.
- **Repositories:** own database reads and writes. Return SQLModel table entities or explicitly typed domain records, not opaque tuples or API request/response DTOs.
- **Tables (`db/tables/`):** contain SQLModel `table=True` entities, persistence constraints, and relationships.
- **API models (`models/`):** contain request/response contracts such as `*Create`, `*Update`, and `*Out`. Keep them distinct from database tables, and expose fields intentionally.
- **Ports (`core/ports/`):** define consumer-owned capability interfaces for external providers. Depend on the capability the application needs, rather than a vendor SDK's full API.
- **Adapters (`adapters/<capability>/`):** implement the matching port. Name them for the kind of capability: vendor wrappers are `*Provider`, storage backends `*Storage`, and caches `*Cache`.
- **Workers (`workers/`):** run expensive or long-lived jobs outside request handlers. Introduce a queue/worker runtime when the application requires it; none is assumed by the starter.

## External providers and imports

- Introduce a port and adapter for a discrete external capability with genuinely swappable implementations. Keep configuration-adjacent infrastructure read throughout the app in `core/`.
- Select implementations in `core/container.py`; cache stable process-wide provider factories when appropriate. Lazy-import an optional or heavy adapter there only when an eager import would unnecessarily load it at startup.
- Centralize SDK environment-variable adaptation in provider construction when an SDK cannot consume the application's settings object. Do not leak vendor environment-variable names into business logic.
- Keep imports at module top level. The only permitted function-level imports are deliberate deferred provider loads in `core/container.py`, matching the architecture checker.
- Fix import cycles at their source. Import a symbol from its defining module instead of a package aggregator that eagerly imports siblings; do not hide the cycle with an inline import.

## Data access and errors

- Put SQL/select/execute operations behind repository methods. Model an unmodeled table instead of reaching around the repository layer with ad hoc SQL.
- Keep transaction ownership explicit at the application-operation boundary. Repository methods do not independently commit pieces of one business operation.
- Return persistence/domain values from repositories and build explicit API output contracts at the response boundary. Do not return database-internal metadata by default.
- Raise application/domain errors from services and translate them into HTTP status codes at the API boundary. Keep business operations usable from workers and tests without an HTTP framework.

## Routes

- Let the route decorator own a fixed response status. Do not return a separate `Response(status_code=204)` when the decorator already declares it.
- Inject form models as dependencies instead of repeating individual form parameters on a route.
- Apply shared role/auth gates once to the router. Add narrower operation-specific gates only where the business rule differs.
- Build services through dependency/container wiring instead of constructing them inside route functions.
- Declare response models, binary media types, and operation identifiers accurately so OpenAPI and the generated frontend client describe the real behavior.

## Tables and API contracts

- Use database-enforced enums for small closed sets rather than free text.
- Match table nullability to valid persisted states and API input requirements. Do not make every request field optional or every column nullable by default.
- Distinguish omitted fields from explicit nulls with Pydantic's `model_fields_set`; do not add parallel `set_x` flags.
- Use SQLModel relationships and intentional typed projections rather than repeatedly hand-mapping the same entity into an output shape across consumers.
- Keep transport contracts in `models/` and table declarations in `db/tables/`; update the contract, exported OpenAPI, and generated client together with `make sdk`.

## Helpers and types

- Extract a helper to `services/utils/` only after a second caller appears or when it is demonstrably domain-pure and takes no service-shaped inputs. Keep single-caller service logic as a private method.
- Give semantically meaningful dictionary keys a domain-named `TypeAlias` rather than repeating bare `str` signatures. Place the alias beside its owning concept.

## Incubating feedback

Keep a one-off review correction here only while its generality is uncertain. Promote recurring corrections into the relevant section and remove the original note. No incubating rules are included in the starter.
