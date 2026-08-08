---
paths:
  - "**/backend/**/*.py"
---

# Backend Rules (FastAPI, Python)

Project rules for the EduSpace backend. The global backend style guide does
not match Python files, so this file is self-contained. Architecture context
lives in docs/ideas/eduspace-architecture.md.

## Stack contract

Python 3.12, FastAPI, SQLAlchemy 2.0 (async engine only), Alembic, Pydantic
v2, uv for packaging, ruff for formatting and linting, mypy strict, pytest
with httpx AsyncClient. Do not introduce another HTTP framework, ORM layer,
or task runner without updating the architecture doc first.

## Modular monolith structure

- Organize `app/` by feature package, not by technical layer. Each feature
  owns `router.py`, `schemas.py`, `service.py`, `models.py`, and `tests/`.
- Routers stay thin: parse and validate input, call one service function,
  shape the response. No database access and no business logic in routers.
- Services own business logic and talk to the database. Cross-feature calls
  go through the other feature's service, never its models directly.

## Async discipline

- Use the async SQLAlchemy engine and `AsyncSession` everywhere. Never
  import the sync `Session`; mixing the two is the primary correctness trap
  in this stack.
- No blocking I/O inside request handlers. Wrap unavoidable sync libraries
  in a thread executor and note why.
- Use the pooled Neon connection string; connections are opened per request
  via a dependency, never at module import time.

## Boundaries and typing

- Every endpoint takes and returns Pydantic schemas. SQLAlchemy models never
  cross the API boundary.
- Schema naming: `ThingCreate`, `ThingRead`, `ThingUpdate` per feature.
- mypy strict must pass. Untyped third-party gaps are handled with a scoped
  ignore and a comment naming the package, never a blanket relaxation.
- Validate at trust boundaries only (request bodies, external APIs, file
  input). Internal helpers trust their typed inputs; an unexpected None is a
  programming error, not something to guard against.

## Dependencies and resources

- Provide resources (database session, settings, current user) through
  FastAPI `Depends` with generator functions (`yield`), so cleanup is
  guaranteed. No module-level global state.
- Configuration comes from environment variables read in one settings
  module. Secrets (`DATABASE_URL`, auth keys, `ANTHROPIC_API_KEY`) exist
  only in backend environment configuration, never in code or the frontend.

## Migrations

- Every model change ships an Alembic migration in the same commit.
- Review autogenerate output by hand before committing; autogenerate misses
  and misreads are expected, not exceptional.
- Once real users exist, schema changes that would break the deployed code
  use the expand-and-contract pattern (migrations run before promotion).

## Tests

- TDD contract-first: the failing httpx `AsyncClient` test against the app
  precedes the endpoint implementation.
- Use the shared `conftest.py` fixtures (app, async session with per-test
  rollback, seeded user). Do not create ad hoc engines or sessions in tests.
- Tests reflect real usage through the HTTP boundary; do not test service
  internals that the contract already covers.
