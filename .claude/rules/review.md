# Review conventions

Apply these checks when reviewing a diff or recently changed code. They complement the frontend and backend rules and require reading relevant consumers, not just changed lines.

## Scan siblings for duplicate shapes

Check whether the same guard, normalization, mapping, fetch-then-check, or rendering shape already exists in a sibling module. Near-identical private helpers growing independently are a signal to share one implementation. A diff can look reasonable alone while becoming the fourth copy of a pattern; read across related files before accepting another copy.

## Check call sites before combining code

Read every consumer of two similar functions, hooks, or components before merging them. Usage determines whether their difference is meaningful, which API is more ergonomic, and the cost of consolidation. Preserve separate implementations when the callers demonstrate real divergence. Choose from usage evidence rather than matching definitions alone.

## Find redundant guards and unreachable branches

Look for conditions made permanently true or false by the change. The code may still execute while one branch has become impossible. Dead-code tools find unreferenced symbols, not every reached-but-redundant guard; check the newly established invariants directly.

## Remove review scaffolding

Do not preserve comments that merely narrate how a change arose during review. A permanent comment needs value for a future reader who has no conversation history. Prefer clear code and follow the project's comment policy.

## Put shared symbols at the right level

Move a shared exception, helper, constant, or type to a neutral shared module rather than making unrelated consumers import from one feature's private module. Keep a single-owner symbol beside its owner. Check the resulting dependency direction and avoid moving something globally solely because its name sounds reusable.

## Watch package aggregators

Check whether importing one symbol through a package `__init__` or barrel pulls in unrelated siblings and their transitive dependencies. Inline imports used to evade cycles and deliberately incomplete aggregators are warning signs. Import from the defining module and correct the dependency graph instead of maintaining workarounds.

## Repair frontend/backend contracts at the source

Investigate hand-written API clients, response reparsing, field-name normalization, dual-shape handling, defensive coercion, and repeated status interpretation. These can indicate an under-specified API rather than a missing frontend utility. Correct the route/schema/media type, export OpenAPI, and regenerate the client so the workaround disappears for every consumer. Check every affected caller after changing the contract.

## Verify the evidence

Distinguish automated checks from a verified user flow. Require relevant tests for changed behavior, inspect changed UI in a running browser, and check that a described recovery action actually recovers. Check the scope of tests, lint exclusions, and architecture rules before assuming they cover a claim. Do not weaken a check to conceal a violation.
