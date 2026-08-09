# EduSpace Architecture Plan

Status: slice 1 delivered, 2026-08-08. The product, the stack, the
authentication design, the interface concept and the visual approach are all
settled. Slices 2 to 7 remain.

## Problem Statement

How might a person preparing for a software engineering role retain and recall what they study, when an immersive programme compresses more material into a few months than anyone still remembers by the time they interview?

## The Product

**Who it serves.** People preparing for software engineering roles through full-time or part-time live remote formats, which includes the author of this repository. The audience and the builder are the same person, and that is a research advantage rather than a coincidence.

**The one problem.** These learners consume an enormous volume of material under time pressure and retain a fraction of it. Notes accumulate in scattered documents, the original sources are rarely revisited, and by interview time the learner can recognise a concept without being able to explain it.

**Why this problem and not another.** The evidence sits in this repository. Over a single working session the author built, by hand, eight reference documents distilled from authoritative sources, each claim linked back to the exact page it came from, each explanation paraphrased rather than copied, the set cross-linked into a graph and mirrored into a knowledge vault. That is the product's core loop performed manually. The alternative direction considered and rejected was interview practice with generated feedback, which is a crowded space, demands evaluation quality that is genuinely hard to reach, and would exercise little engineering beyond calling a model.

**The core loop.** A learner adds a source, the system distils it into atomic study notes that cite their origin, the notes are embedded for retrieval, and a review queue returns them on a schedule. Questions asked against the corpus are answered from the learner's own material with citations, never from the model's general knowledge alone.

**MVP scope.** Adding a source, generating and editing notes from it, semantic retrieval over those notes, and a daily review queue. The single assumption the MVP tests is whether a learner comes back to review, because a study tool that is not reopened has failed regardless of how good its generation is.

**Out of scope for the MVP.** Video and audio ingestion, shared or public decks, a mobile application, a pre-built content library, mock interviewing, and any cohort or learning-management features. Each is defensible later and all of them would delay the one question the MVP exists to answer.

## Dual Goal and How Conflicts Resolve

Building this is simultaneously the author's career-launch portfolio piece, so the repository has two audiences: the learner who uses the product and the engineer who reviews the code. Where the two goals conflict, product focus wins, because a narrow finished product is stronger evidence of engineering judgement than a broad unfinished one. Breadth is demonstrated through how the work is done rather than through how many features exist.

## Summary

A single monorepo holds a TanStack Start (React, SSR) frontend and a FastAPI backend, both deployed to Vercel, with Neon providing Postgres, per-preview database branches, and pgvector for retrieval. Authentication is implemented in FastAPI against Google OAuth 2.0, so no managed authentication service sits on the critical path and no password is ever stored. Every choice is weighted toward transfer from Node.js: FastAPI's async routing reads like Express, Pydantic plays the role TypeScript interfaces play while adding runtime validation, uv gives Python the pnpm workflow, and Alembic fills the Prisma Migrate slot. The first three slices produce a deployed, authenticated, database-connected hello world under full CI before any product code exists. The AI work is structural rather than decorative and ships in slice 5, immediately after the first product slice establishes the tables it writes into. Development follows outside-in TDD, and a reusable feature template is extracted from the first real feature rather than designed in advance.

## Stack

| Layer | Choice | Rationale |
| --- | --- | --- |
| Frontend framework | TanStack Start (React, SSR), pinned to 1.168.40 | Server rendering with typed file-based routing built in; remains a Vite plugin, so Vitest, ESLint, and Prettier carry over. Still a Release Candidate despite the 1.x registry number, hence the exact pin. |
| Styling | Hand-authored CSS with a custom-property token layer, plus Radix primitives for dialog, popover and combobox only | Uses the CSS knowledge the reference library exists to teach, and keeps the interface from looking like every other component-library application. The cost is that Tailwind appears in more job descriptions. |
| Frontend effect system | Effect v3, pinned to 3.22.1 (4.0 is still beta) | Daily generator practice via `Effect.gen`; typed error channels for API calls. Scoped to the API client seam only. |
| Backend framework | FastAPI | Async handlers and decorator routing read like Express; Pydantic replaces zod-style validation at the boundary. |
| ORM / DB access | SQLAlchemy 2.0 (async) + Alembic | The ecosystem standard with a fully typed 2.0 API; Alembic is the Prisma Migrate equivalent. |
| Database | Neon (serverless Postgres) | Pre-approved; branch-per-preview workflow; pgvector carries the retrieval feature, so no separate vector store is needed. Use the pooled connection string. |
| AI model access | Anthropic API through the official Python SDK | `AsyncAnthropic` matches the async backend, streaming pairs with server-sent events, and structured outputs validate through the same Pydantic layer as every other boundary. |
| Embeddings | Voyage AI `voyage-4-lite`, 1024 dimensions | Anthropic offers no embeddings API and recommends Voyage. Price matches OpenAI's cheapest, 1024 dimensions keeps the HNSW index smaller than OpenAI's 1536 default and sits inside pgvector's 2000 ceiling, and Matryoshka truncation allows the dimension to fall later without changing vendor. |
| Retrieval store | pgvector inside the existing Neon database, `vector(1024)` with an HNSW index | Retrieval becomes a migration and a query rather than a second service to operate, deploy, and pay for. |
| Auth | Google OAuth 2.0 through Authlib, with sessions issued by FastAPI | No password is ever stored, which removes the class of risk that makes self-implemented authentication reckless, and no email provider is required because Google owns verification and recovery. Authlib supplies protocol mechanics only, never security decisions. |
| Deployment | Vercel (two projects: Start app, FastAPI functions) | Documented FastAPI auto-detection on the Python runtime plus SSR hosting via Nitro; preview deploys per PR. |
| Package managers | uv (Python), pnpm (TypeScript) | `uv add` and `uv run` mirror the pnpm workflow and hide virtualenv mechanics behind a lockfile. |
| Unit testing | pytest + httpx (backend), Vitest + React Testing Library (frontend) | pytest is the Python default; Vitest reuses the Vite config. |
| End-to-end testing | Playwright, in a root `e2e/` workspace package | Runs against each PR's Vercel preview deployment with its own Neon branch; tests the real stack. |
| CI | GitHub Actions | Quality gate: lint, type check, unit tests, Playwright; required checks via branch protection. |
| CD | Vercel Git integration | Preview per PR, production on merge to `main`; no deploy scripting in Actions. |
| Pre-commit hooks | pre-commit framework at repo root | One hook runner covering both languages. |

Quality tooling installed in slice 1. Python: ruff (formatter and linter), mypy strict, pytest. TypeScript: Prettier, ESLint with `react` and `react-hooks` plugins, `tsc --noEmit`, Vitest.

## Repository Layout

Monorepo, single git repository. The pre-existing empty `app/` folder is superseded; `notes/` (an Obsidian vault) is moved out or gitignored.

```
fullstack/
├── backend/
│   ├── app/                 # main.py plus feature packages (modular monolith)
│   ├── migrations/          # Alembic
│   ├── tests/
│   └── pyproject.toml       # uv-managed
├── frontend/
│   ├── src/                 # TanStack Start app (src/routes/, api client seam)
│   ├── tests/
│   └── package.json         # pnpm
├── e2e/                     # Playwright workspace package
├── docs/                    # symlinked into both Obsidian vaults
│   ├── README.md            # index note, the entry point in Obsidian
│   ├── ideas/               # this plan
│   ├── reference/           # study material plus vendored examples
│   └── templates/           # feature.md, extracted after slice 4
├── notes/                   # Obsidian project vault, gitignored
├── .claude/rules/           # code-rules-backend.md, code-rules-frontend.md
├── .github/workflows/       # ci.yml, e2e.yml, production migration job
├── .pre-commit-config.yaml
├── .gitignore
└── README.md
```

## Architecture Principles

1. **Modular monolith.** The backend organizes by feature package, which the product makes concrete as `sources/`, `notes/`, `distillation/`, `retrieval/`, and `review/`, each owning its routers, schemas, services, models, and tests. No microservices; decomposition waits for real boundaries.
2. **Server boundary rule.** TanStack Start's server side handles view concerns only, meaning SSR data loading and the forwarding of the session cookie. All domain and data logic lives in FastAPI. Loaders call the API; they never touch the database. Session ownership is stated explicitly so that slice 3 does not have to argue about it: the browser holds an opaque session cookie, the Start server forwards that cookie without reading it, and FastAPI is the only component that creates, validates or revokes a session record.
3. **Effect boundary rule.** Effect lives only in the frontend API client module. Effects are run with `Effect.runPromise` at the module edge; loaders, TanStack Query, and components see plain Promises. Removal, if ever needed, is a one-directory rewrite.
4. **Typed at every boundary.** Pydantic schemas on the backend, TypeScript plus `Data.TaggedError` error channels on the frontend, strict type checking in CI on both sides.
5. **Async first.** All backend I/O uses the async SQLAlchemy engine consistently; mixing sync and async APIs is the known beginner trap.
6. **The mechanism is visible.** Provenance and retrieval are rendered rather than concealed. A generated note shows the source passage that produced it, side by side, and a question shows which notes were retrieved and how closely each matched. The corpus map in slice 6 extends the same idea to the embedding space itself. This is the product's differentiator, so it is a design constraint rather than an embellishment.

## Working Method

**Outside-in TDD per slice:** write the failing Playwright spec for the user journey, then the failing pytest for the API contract (httpx `AsyncClient`), implement to green, then failing Vitest tests for loader and component behavior, implement to green. The slice is done when the Playwright spec passes against the preview deployment. Unit tests appear where logic warrants them; the pyramid stays lean.

**Exemplar-first template:** slice 4 builds the first product feature end to end as the exemplar. Immediately after it ships, extract `docs/templates/feature.md`, a checklist naming every file a feature touches, with the exemplar cited as the living reference. Later features copy that shape. No code generator until copying becomes a measured bottleneck.

**Test infrastructure built once (slices 2 and 3):** backend `conftest.py` with app fixture, async session fixture with per-test rollback, and a seeded-user helper; frontend render helper wrapping router and query providers. Fast local test database: start with a dedicated Neon `test` branch; switch to a local Postgres container only if loop latency becomes unpleasant.

## CI/CD Pipeline

1. `ci.yml` on every push and PR, path-filtered: backend job (`uv sync`, ruff check and format check, mypy, pytest) and frontend job (pnpm install, Prettier check, ESLint, `tsc --noEmit`, Vitest).
2. `e2e.yml` on the Vercel `deployment_status` ready event: apply new Alembic migrations to the preview's Neon branch, then run Playwright against the preview URL.
3. Production migrations: a job on `main` runs `alembic upgrade head` against production before the deployment is promoted. Schema changes that would break running code use the expand-and-contract pattern once real users exist.

## Vertical Slices

1. **Skeleton and quality gate.** *(Delivered 2026-08-08, pending the first push.)* Git init, both project scaffolds, all quality tooling, pre-commit, `ci.yml`, one trivial test per side. A root `Makefile` holds the single definition of the quality gate, which CI invokes rather than repeating. Done: CI green on a pushed commit; pre-commit rejects a misformatted file.
2. **Deployed hello world with database and SSR proof.** Health endpoint running `SELECT 1` through the async engine; Start page renders the value server-side (visible in view-source); Vercel projects and Neon integration configured; `e2e/` package with the smoke spec; `e2e.yml`; the health fetch becomes the first Effect program; pytest and Vitest fixture foundations. Done: production URL serves the database-backed value in raw HTML and Playwright is green against the preview.
3. **Authentication end to end.** A Google OAuth 2.0 client and its consent screen; the authorization code flow with PKCE implemented in FastAPI through Authlib, including state validation; an owned `users` table and a `sessions` table, with the opaque session identifier returned in an `HttpOnly`, `Secure`, `SameSite=Lax` cookie; a `Depends` dependency resolving the current user; `GET /api/me`; the Start server forwarding the cookie on SSR loads; a seeded-user fixture; a Playwright journey reusing `storageState`. Done: an unauthenticated request returns 401 in production, a signed-in session shows the user's email, signing out deletes the session row so the cookie stops working, and the Playwright journey is green. One item is confirmed against Google's documentation before the flow is built rather than assumed: whether the consent screen requires verification for the scopes used, and whether the testing-mode user cap applies.
4. **Sources and notes, without AI.** The exemplar feature and the smallest thing that is genuinely useful: a learner creates a source (a title and a URL or pasted text), writes notes against it by hand, and lists and reads them back. Touches the first `sources` and `notes` feature packages, their migrations, the route modules, and one Playwright journey. Depends on slice 3. Done: a signed-in learner creates a source and a note in production, both survive a reload, and the Playwright journey is green. The template `docs/templates/feature.md` is extracted immediately afterwards, because this slice is the living reference it cites.

5. **AI distillation with citations.** A learner pastes or links a source and receives generated study notes, each carrying the passage it came from, which the learner then edits and saves. Touches a new `distillation` service calling `AsyncAnthropic`, a streaming endpoint using server-sent events, Pydantic models for the structured output, and a review-and-save interface that shows the source and the generated notes side by side, highlighting the passage a note came from when that note is focused. This slice also carries the evaluation harness, which is a named deliverable rather than a nicety: roughly twenty source passages with hand-written expectations, a runner executing distillation across them, and scored checks covering schema validity, citation presence, whether each cited span actually contains the claim it supports, and note yield per source. It runs manually and on a weekly schedule, never per commit, because model calls cost money without adding signal at that frequency. Budget 8 to 12 hours for it. Depends on slice 4, because generation writes into the tables that slice created. Done: pasted text produces citation-bearing notes in production, the stream renders progressively, the source passage highlights on focus, a model failure surfaces as a typed error rather than a blank screen, the contract test asserts the shape of the structured output against a recorded response, and the harness produces a score that a later change can be compared against.

6. **Embeddings and grounded retrieval.** Notes are embedded on save through Voyage `voyage-4-lite`, and the learner asks a question that is answered from their own corpus with citations back to the source. Touches an Alembic migration enabling the `vector` extension and adding a `vector(1024)` column with an HNSW index, an embedding step in the note service, a retrieval query using cosine distance, and the question interface. Per principle 6 the retrieval is shown rather than hidden, so the answer names the notes it drew on and how closely each matched. Depends on slice 5. Done: a question returns an answer citing the learner's own notes, the retrieved set is visible alongside the answer, and a question with no relevant material produces an explicit refusal rather than an invention.

6b. **The corpus map.** The signature piece, and the reason the embeddings are worth computing beyond search. Note embeddings are projected into two dimensions and rendered as an interactive canvas in which distance means semantic similarity, so clusters become visible topics, empty regions become visible gaps, and colouring by review status turns "what am I forgetting" into a picture rather than a queue length. Touches a projection step in the retrieval package, a cached projection column with incremental recomputation, and the canvas interface. Budget 30 to 40 hours. Depends on slice 6. The condition on which this slice was accepted is binding: the map becomes the entry point to review rather than a separate visualisation tab, because a map that has to be sought out is opened once and never again. It is also the first thing cut if slices 2 and 3 overrun. Done: a learner with at least fifty notes sees their corpus laid out, clicking a region starts a review of it, and adding a note updates the projection without recomputing the whole corpus.

7. **Review scheduling.** A daily queue returns notes for recall and records how well each was remembered, which is the slice that tests the MVP's single assumption about whether learners return. Touches a `review` feature package holding the scheduling algorithm as a pure, unit-tested function, plus the queue interface. Depends on slice 4 and gains value from slices 5 and 6. Done: grading a note changes when it next appears, the scheduling function is covered by tests that pin its arithmetic, and the queue is empty when nothing is due.

## AI Engineering Notes

These decisions apply to slices 5 and 6 and are recorded here so the slices do not relitigate them. Generation runs as an async FastAPI route calling `AsyncAnthropic`, and the response streams to the frontend over server-sent events, which keeps the interactive path inside Vercel's function duration limits. Structured outputs are generally available in the Anthropic SDK through `client.messages.parse(output_format=Model)`, which returns a validated Pydantic instance on `response.parsed_output` and requires no beta header, so no tool-use workaround is needed and a malformed response fails loudly rather than propagating. Embeddings come from Voyage AI, because Anthropic offers no embeddings API and recommends Voyage in its own documentation. Retrieval uses pgvector in the existing database with an HNSW index and cosine distance. Any bulk workload, such as re-embedding an entire corpus after a model change, belongs to the Anthropic Batches API or a small worker rather than a request handler, and that decision belongs to the slice that first needs it. The API key lives exclusively in backend environment variables and never reaches the Start server or the client bundle.

Two disciplines matter more than the mechanics. Every generated claim carries a citation to the passage that produced it, because an uncited study note is indistinguishable from a hallucination at review time. Retrieval always precedes generation for questions, so an empty retrieval produces an honest refusal rather than a fluent guess.

## What This Must Demonstrate

Because the repository is also the portfolio piece, an engineer reviewing it should be able to see the following without being told. The code is typed end to end and CI enforces that on both languages. Tests were written before implementations and run against a real database and a real deployment rather than mocks alone. Schema changes are versioned migrations with a production path, not hand-run SQL. The AI work is retrieval-grounded and citation-bearing rather than a wrapper around a chat endpoint, which is the difference between an engineer who has integrated a model and one who has called one. Architectural decisions and their trade-offs are written down, which the documents in `docs/` already evidence. The README lets a reviewer run the project locally in one command and reach the deployed instance in one click.

## Key Assumptions

- [x] A1 (resolved): React over Vue, confirmed by the user.
- [x] A2 (resolved): The product serves people preparing for software engineering roles, and building it is also the author's portfolio piece.
- [ ] A6: Learners will return to review. This is the MVP's load-bearing assumption, and slice 7 is what tests it. The measure is whether the author personally reopens the queue on days when nothing obliges them to.
- [ ] A7: Generated notes from a learner's chosen source are more useful than notes they would have written themselves. The test is whether the author keeps the generated notes or rewrites them, since a high rewrite rate means the distillation is decoration.
- [ ] A8: Citation-grounded answers are the differentiator against general-purpose assistants. This is unproven and the crowded-market risk below depends on it.
- [x] A3 (resolved): GitHub hosts the repository publicly from the first commit. The vendored RefactoringGuru examples are excluded from version control, because their CC BY-NC-ND 4.0 licence is incompatible with redistribution here.
- [x] A4 (resolved): Vercel's Python limits are comfortable. Fluid compute is the default for new projects and allows a 300 second maximum function duration on Hobby, with Pro reaching 800. Streaming distillation fits well inside that. WebSockets remain unavailable, which only matters if a realtime feature is ever added.
- [x] A5 (replaced): Neon Auth left the stack when it was renamed to Managed Better Auth and entered Beta. Authentication is now implemented in FastAPI, so there is no third-party claim left to test.
- [ ] A9: Google OAuth through Authlib works from a FastAPI application running on Vercel Python functions, and the session cookie is visible to both Vercel projects. Slice 3 proves this before any product code, exactly as the original A5 was meant to.
- [ ] A10: Slice 3 completes by 2026-09-22. This is a target derived from the 10 to 20 hour weekly budget rather than a date the author has confirmed, and it is recorded so that a slip is visible rather than silent.

## Not Doing (and why)

- **Next.js**: would add a second server framework in Node and split backend learning across two languages; TanStack Start keeps SSR in TypeScript while domain logic stays in Python.
- **Microservices or event-driven decomposition**: a scale response, not a starting point; pure overhead for a solo greenfield build.
- **Code generator for the feature template**: a checklist plus a living exemplar gives the consistency without the maintenance burden.
- **Effect beyond the API client seam**: prevents the steepest library in the stack from colonizing framework idioms.
- **AI before slice 4**: generation writes into the notes tables, so the tables come first. This is sequencing, not deferral, and the gap is one small slice.
- **A separate vector database**: pgvector inside the existing Neon database removes an entire service from the operational surface at this scale.
- **Fine-tuning or a self-hosted model**: neither addresses retention, and both add cost and operational weight the product does not need.
- **Mock interviewing and a content library**: the rejected product directions, kept out so the one assumption about retention can be answered cleanly.
- **Deploy scripting in GitHub Actions**: Vercel's Git integration already owns builds and promotion.

## Risks and Open Questions

1. **A crowded category.** Source-grounded question answering and flashcard generation already exist in general-purpose tools, so the differentiator has to be the combination of the learner's own chosen sources, citations back to those sources, and scheduled recall against them. This is assumption A8 and it is unproven. The honest mitigation is that the first user is the author, so the product can be judged by whether it is actually used rather than by market reasoning.
2. **Generation quality is the product.** If distilled notes are mediocre, no amount of engineering rescues the experience, and the failure will be quiet because a fluent wrong note reads like a right one. Slice 5 therefore ships with the citation requirement rather than adding it later, since a citation is what makes a bad note visible.
3. **Cost per learner is only half modelled.** Embedding is now known to be negligible: at Voyage's $0.02 per million tokens, a corpus of a thousand notes costs roughly two tenths of a cent and a hundred thousand notes costs twenty cents. The entire per-learner budget is therefore distillation, which makes the model tier chosen in slice 5 the only variable that matters. That choice is made there against verified prices, with a per-user ceiling set at the same time rather than discovered from an invoice.
4. **Learning-curve stacking.** Python and FastAPI, TanStack Start SSR, and Effect arrive together. Mitigations: slices 1 to 3 involve almost no Effect surface, and each has a bounded seam.
5. **TanStack Start maturity.** Younger than Next.js; pin exact versions and treat upgrades as deliberate tasks. TanStack Router underneath is mature.
6. **Self-implemented authentication.** Writing authentication rather than buying it carries obvious risk, which the OAuth-only decision bounds: no password is stored, no reset or verification flow exists, and Authlib supplies the protocol mechanics. What remains genuinely this project's responsibility is session handling, meaning cookie flags, state validation against cross-site request forgery, and revocation. Those are reviewed deliberately in slice 3 rather than assumed.
7. **Serverless constraints.** The pooled connection string is mandatory and WebSockets are unavailable on functions. The duration cap turned out to be far less pressing than assumed, since fluid compute allows 300 seconds on Hobby, so streaming generation is comfortable. Bulk re-embedding still needs a different home than a request handler.
8. **Express-to-Python friction.** Alembic autogenerate diffs need human review; strict mypy complains about untyped third-party packages; use the async engine consistently.
9. **Retired.** This entry recorded that seeding a Neon Auth test user for Playwright was an unsolved problem. Owning the users table makes seeding an ordinary database insert, so implementing authentication in FastAPI removed the risk rather than mitigating it.
10. **Testing generative output.** Assertions cannot pin the wording of a model response, so slice 5 tests the structure, the presence of citations, and the failure path against recorded responses, while quality stays a human judgement recorded against assumption A7.
11. **Pipeline plumbing.** The `deployment_status` trigger and preview URL extraction remain the fiddliest pipeline pieces and are budgeted into slice 2. One part of this is already answered: Nitro auto-detects Vercel with zero configuration, so no preset needs declaring, and `NITRO_PRESET=vercel` exists only as an override.
12. **Resolved.** Every decision this entry deferred is now made. Python is pinned to 3.12 to match Vercel's default runtime, Node to 24.18.0 in `.nvmrc`, and pnpm to 11.20.0 through `packageManager`, each in exactly one place. The two-project Vercel setup stands, and it brings one open question into slice 2: because the Start application and the API are separate deployments, the session cookie must be visible to both, which forces a choice between one apex domain split by path and two subdomains with a scoped cookie domain. The `notes/` question is settled: the Obsidian project vault stays on disk, is excluded from version control, and reaches the documentation through a relative symlink named `docs`, while the personal vault at `~/Documents/Notes` reaches the same folder through a link named `eduspace-docs`.
