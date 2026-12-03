---
paths:
  - 'web/**'
---

# Frontend conventions

## API and data layer

- Use Orval-generated SWR hooks for React reads and mutations. Use their mutation trigger and pending state instead of wrapping bare fetchers in hand-written `useSWR` calls or maintaining duplicate submission state.
- Use generated query-key helpers when cache coordination is needed. Do not reconstruct URL-derived SWR keys by hand.
- Reserve generated bare fetchers for non-React execution, such as server handlers, workers, or an explicit service module. A Zustand store action is not an API execution context: stores remain state-only.
- Use generated typed enums and response models. Do not redefine SDK values as local string unions or normalize an already typed response into a second competing shape.
- Fix an inaccurate backend schema or media type at the source and regenerate the client. Do not patch the contract separately in each frontend consumer.

## Types and constants

- Represent a closed set of frontend-owned string values with a const-object enum so renames have one symbolic source:

  ```ts
  export const ItemStatus = {
    pending: 'pending',
    complete: 'complete',
  } as const
  export type ItemStatus = (typeof ItemStatus)[keyof typeof ItemStatus]
  ```

- Put route paths used in two or more files in a typed `Route` constant in `lib/routes.ts`. Ordinary `router.push()` strings do not provide a shared source of truth.

## File organization

- Keep an entry component beside its subcomponent directory: `item-view.tsx` plus `item-view/`, rather than `item-view/index.tsx`. Match sibling structure consistently.
- Move static option catalogs, choice tables, lookup records, demo fixtures, ordering arrays, and their associated types into a sibling data module. Extract at roughly 20 lines, or earlier when the block is a meaningful reusable catalog; leave a lone string or a few local constants inline.
- Keep pure data modules independent of React and `'use client'` so they can be reused and tested without rendering components.
- Place a shared component, helper, or type at a neutral shared level. Do not make several features import a shared abstraction from one feature's private directory.

## Rendering and JSX

- Follow the mechanical JSX rules enforced in `web/eslint.config.mjs`: no nested ternaries, block-bodied `.map`/`.flatMap` callbacks inside JSX, conditional inline style objects, or multi-statement inline event handlers.
- Derive view models, named style values, and named event handlers above the return. Build content-data arrays and objects there; keep simple single-value prop literals inline.
- Extract a render branch that owns its own behavior. Hooks or handlers needed only by that branch are a reliable extraction signal.

## Hooks and state

- Extract orchestration into a custom hook in `hooks/` when a component contains roughly 20 or more lines of state, effects, callbacks, memoization, or I/O and only a thin render. Leave the component focused on what it renders and the hook on how it behaves.
- Keep small, local UI state in its component when extraction would create an artificial abstraction, particularly state tied closely to a local DOM ref. Conditional rendering that reads a hook's returned state is not a reason to keep orchestration inline.
- Keep Zustand stores state-only. Store actions are pure transitions: no API calls, toasts, object-URL creation, or other I/O or UX effects. Put those flows in hooks or service modules that call store setters; components use the hook for the flow.
- Name stores for the state they own: `*-settings-store` for persisted preferences, `*-view-store` for per-entity view state, and `*-ui-store` for surface/session state. Keep server data in SWR.
- Stabilize callbacks needed by an internal effect inside the hook, using a ref or a supported stable-event pattern. Callers should be able to pass handlers inline without supplying their own memoization ritual.
- Put cross-cutting user preferences in a global settings store, rather than a feature-specific store.
- Give each value one owner. Do not mirror the same value in both a store and component state or maintain separate caches for local-created and server-fetched copies of the same resource.
- Give expensive cached resources the lifetime of the resource, rather than the mounting component. Use a bounded cache keyed by a stable ID and clean up resources such as object URLs when evicting entries. Keep user-specific server caches isolated to the appropriate request or user.

## Refactoring large components

- Read every consumer of a large component and its props or modes before extracting it. Delete branches whose consumers are gone rather than preserving dead behavior through a refactor.
- Check consumers of UI exports directly when a dead-code configuration treats the UI directory as an entry point. An entry-point exemption does not establish that an export is used.

## Derived display

- Route all displays of a shared, preference-dependent value through one formatter or hook. Read raw fields behind that boundary so a locale, unit, or display preference cannot silently apply on one surface and be ignored on another.

## UI quality

- Use semantic theme tokens and shared component variants instead of repeating raw color and typography choices at call sites.
- Use semantic controls, accessible names, visible focus, associated labels, and keyboard-operable interactions. Include loading, empty, error, disabled, and success states where the flow needs them.
- Check changed layouts at the relevant narrow and wide widths in a running browser. Automated code checks do not establish visual quality or interaction correctness.
- Reuse the project's existing UI primitives. This starter does not prescribe or install a component library.
