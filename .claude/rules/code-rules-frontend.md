---
paths:
  - "**/frontend/**/*.{ts,tsx}"
  - "**/e2e/**/*.ts"
---

# Frontend Rules (TanStack Start, Effect, Playwright)

Project rules for the EduSpace frontend and e2e suite. The global frontend
and React style guides load automatically for these files and remain in
force; this file adds only project-specific decisions. Architecture context
lives in docs/ideas/eduspace-architecture.md.

## Stack contract

TanStack Start with TanStack Router (file-based routes), React, TypeScript
strict, Effect v3 (pinned to 3.x), Vitest with React Testing Library, and
Playwright in the root `e2e/` package. Do not add state management or data
fetching libraries beyond what Start and TanStack Query provide.

## Server boundary

- Start's server side handles view concerns only: SSR data loading, session
  cookies, and proxying to the API. Domain and data logic lives in FastAPI.
- Never access the database, secrets, or backend services directly from
  Start server functions; every data need goes through the FastAPI API.
- Nothing secret enters the client bundle; only explicitly public
  environment variables are referenced in browser-reachable code.

## Effect seam

- Effect is confined to the API client module (`src/api/`). No file outside
  it imports from `effect`.
- Client programs are written with `Effect.gen` generators and `yield*`.
- Failures are modeled as `Data.TaggedError` classes (`ApiError`,
  `AuthError`, `ValidationError`), giving each call a typed error channel.
- Effects are executed with `Effect.runPromise` at the module edge; loaders,
  TanStack Query, and components receive plain Promises and typed results.

## Data flow

- Data enters routes through loaders and server functions; components do
  not fetch. All HTTP goes through the API client seam, never bare `fetch`
  elsewhere.
- API endpoint paths are named constants in the client module, not inline
  strings at call sites.

## Tests

- TDD order per slice: failing Playwright journey first, then failing
  Vitest tests for loader and component behavior, then implementation.
- Vitest with React Testing Library asserts user-visible behavior through
  the shared render helper (router and query providers included); do not
  test implementation details or Effect internals.
- Playwright covers one journey per slice, runs against the Vercel preview
  URL, and reuses authentication via `storageState`. Select elements by
  accessible role or label first, `data-testid` only when semantics do not
  identify the element.
