# EduSpace

A source-grounded study system for people preparing for software engineering
roles. A learner adds a source, the system distils it into atomic study notes
that each cite the passage they came from, those notes are embedded for
semantic retrieval, and a review queue returns them on a schedule. Questions
asked against the corpus are answered from the learner's own material with
citations, never from a model's general knowledge alone.

The problem it addresses is retention rather than access. Someone working
through an intensive programme consumes far more material than they retain,
their notes scatter across documents, the original sources are rarely
revisited, and by interview time they recognise a concept without being able
to explain it.

**Status: slice 1 of 7.** The repository skeleton and the quality gate are in
place. No product feature ships yet, and nothing is deployed. The delivery
plan, the architectural decisions and the reasoning behind each choice are
recorded in [docs/ideas/eduspace-architecture.md](docs/ideas/eduspace-architecture.md).

## Stack

| Layer | Choice |
| --- | --- |
| Frontend | TanStack Start (React 19, SSR) with TanStack Query and Router |
| Frontend effects | Effect v3, confined to the API client seam |
| Backend | FastAPI with Pydantic v2 and SQLAlchemy 2.0 on the async engine |
| Database | Neon serverless Postgres, with pgvector for retrieval |
| Authentication | Google OAuth 2.0 through Authlib, sessions issued by FastAPI |
| AI | Anthropic API for distillation, Voyage AI for embeddings |
| Deployment | Vercel, one project for the Start application and one for the API |
| Tooling | uv and pnpm, ruff and mypy, ESLint and Prettier, pytest and Vitest |

Styling is hand-authored CSS with a custom-property token layer. No utility
framework and no component library are used, save for headless primitives
where accessibility is genuinely hard.

## Running locally

The prerequisites are [uv](https://docs.astral.sh/uv/), `make`, and Node
24.18.0, which [nvm](https://github.com/nvm-sh/nvm) will select from
`.nvmrc`. Python 3.12 is installed by uv, and pnpm arrives through Corepack.

```bash
nvm use && make setup
```

That installs every dependency in both languages and registers the git hooks.
Each application then runs on its own, since nothing yet connects them:

```bash
make dev-frontend
```

```bash
make dev-backend
```

## Quality gate

```bash
make check
```

This runs exactly what continuous integration runs, because the workflow
invokes the same `Makefile` targets rather than repeating the commands. The
backend half checks formatting with ruff, lints with ruff, type checks with
mypy under strict, and runs pytest. The frontend half checks formatting with
Prettier, lints with ESLint, type checks with `tsc --noEmit`, and runs Vitest.

A pre-commit hook runs the fast subset on every commit, meaning formatters,
file hygiene, and strict typing on the backend. Tests and the TypeScript
compiler are deliberately left to continuous integration, so a commit never
waits on them.

## Repository layout

```
backend/     FastAPI application, organised by feature package
frontend/    TanStack Start application
docs/        The plan, the architectural decisions, and a study reference library
.claude/     Path-scoped coding rules for each language
```

## Documentation

[docs/README.md](docs/README.md) indexes everything, comprising the
architecture plan and nine reference documents on design patterns,
refactoring, code smells, React, TanStack Query, testing, dependency
injection, JavaScript reactivity, and CSS. Each one states where its content
came from and marks project-specific guidance with the prefix "Here:".
