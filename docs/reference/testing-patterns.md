# Testing Patterns Reference

This document analyses the test suite of `kentcdodds.com`, pinned at commit
`ab96e5a7f86ecdf81cb73da2d343ca17a581edb2` from 7 August 2026. The
repository was cloned and the files were read directly rather than
summarised from documentation, which matters because the repository ships
its own conventions file and the interesting findings are precisely where
the code departs from it. Every pattern below carries a link to the exact
file at the pinned commit, so the citations cannot rot. Project-specific
guidance is marked "Here:" and covers both the TypeScript and the Python
side of this stack.

**Why this repository.** Kent C. Dodds wrote Testing Library and the
testing-trophy argument, so his own production codebase is the strongest
available evidence of what he actually does rather than what he recommends
in the abstract. The two turn out to differ in an instructive way.

**Scope and honesty about it.** The analysis covers `services/site/app`,
which holds 77 of the repository's 132 test files, together with the shared
harness in `services/site/tests` and the mock layer in
`services/site/mocks`. Quantitative claims were established by counting
across all 77 files. Qualitative claims come from reading a sample in full:
the loader test, an action test, a browser test, the smallest utility test,
the header test, the harness files, and the mock aggregator. The worker
suites under `services/site-worker` and `services/search-worker`, the build
scripts under `other/__tests__`, and the Playwright end-to-end specs were
not examined, so nothing here should be taken as describing them.

## The Corpus in Numbers

These counts were taken across `services/site/app` at the pinned commit and
are worth stating before any interpretation, because they contradict what
most readers expect from this author.

| Measure | Count |
| --- | --- |
| Test files | 77 |
| Running in Node | 73 |
| Running in a real browser | 4 |
| Top-level `test()` calls | 278 |
| Files using `describe` | 20 (23 calls in total) |
| Files using `beforeEach` | 4 |
| Files using `afterEach` | 11 |
| Files using `vi.mock` | 24 (63 calls) |
| Files using a `using` declaration | 6 |

The headline is the first ratio. The author of Testing Library runs
ninety-five per cent of his tests in Node against plain functions, and
reserves the browser for four cases. The lesson is not that component tests
are worthless; it is that most of what a web application can get wrong lives
in server logic, and that logic is cheapest to test when it has been
extracted into functions that take arguments and return values.

## File Organisation

### Tests Sit Beside the Code in `__tests__` Directories
Each source directory owns a `__tests__` sibling, so `app/utils/seo.ts` is
tested by `app/utils/__tests__/seo.test.ts`. Nothing is gathered into a
distant top-level test tree, which means a module and its test move, rename,
and get deleted together.

Transferability: this works identically in any stack. Python's convention
differs, since pytest discovers `test_*.py`, but the co-location principle
holds and the backend rules for this project already require a `tests/`
directory inside each feature package.

### The Suffix Names the Tier, and Globs Enforce It
Three suffixes appear, and only one of them selects a runner. A plain
`.test.ts` runs in Node. A `.test.browser.tsx` runs in a real browser. A
`.server.test.ts` also runs in Node, because `.server.` mirrors the suffix
of the module under test rather than instructing the runner.

The partition is done entirely by glob in two configuration files. The Node
config includes `**/__tests__/**` and explicitly excludes
`**/*.test.browser.*`, while the browser config includes only
`**/*.test.browser.*`. Nothing about directory structure decides the tier.

- [vitest.config.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/vitest.config.ts)
- [vitest.browser.config.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/vitest.browser.config.ts)

The browser tier runs headless Chromium through the Playwright provider, not
jsdom, so the four browser tests exercise a real rendering engine with real
timers and real event dispatch.

Here: this project already separates tiers by runner rather than by suffix,
since pytest and Vitest and Playwright are three distinct commands. The
transferable idea is the naming discipline, meaning that a reader should be
able to tell from a filename alone which tier a test belongs to and
therefore how long it takes to run.

## Test Structure

### Flat Top-Level Tests Are the Default
The dominant shape is a file of top-level `test()` calls with no wrapper and
no hooks. The smallest example in the suite is twenty-one lines long and
contains two tests, each of which sets up its own data inline.

- [years-teaching.test.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/app/utils/__tests__/years-teaching.test.ts)

```ts
test('getYearsTeaching returns calendar years since teaching start', () => {
	expect(getYearsTeaching(new Date(`${TEACHING_STARTED_YEAR}-06-01`))).toBe(0)
	expect(getYearsTeaching(new Date('2026-07-28'))).toBe(12)
})
```

The benefit is that a failing test can be read from its first line to its
last without scrolling elsewhere to discover what state it inherited.

### `describe` Is a Subject Label, Not a Grouping Device
The stated convention forbids `describe`, yet twenty files use it. Reading
the titles resolves the apparent contradiction immediately, because almost
every one of them is the name of a single exported function:
`applySecurityHeaders`, `resolveGitHubMdxFromDirList`,
`parseListObjectsV2Xml`, `normalizeNotFoundUrl`, `useCountdown`,
`computeCallKentEpisodeArtLayout`.

With twenty-three `describe` calls spread across twenty files, the average is
barely above one per file, which confirms that nesting is genuinely absent.
The precise rule is therefore this: a file uses one `describe` per exported
subject when naming that subject in every individual test title would be
repetitive, and it never nests. The wrapper labels, it does not organise.

- [security-headers.server.test.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/app/utils/__tests__/security-headers.server.test.ts)

Here: pytest's equivalent temptation is the test class, and the same rule
applies. Module-level test functions are the default, and a class earns its
place only as a label for one subject, never as a place to hang shared
state.

### Shared Setup Is a Function Called Explicitly, Not a Hook
The loader test needs the same three lines before each of its four cases. It
does not use `beforeEach`. It declares a plain `setup()` function and calls
it as the first statement of every test.

- [blog-slug-loader.test.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/app/routes/blog_/__tests__/blog-slug-loader.test.ts)

```ts
function setup() {
	vi.clearAllMocks()
	sessionServerMocks.getUser.mockResolvedValue(null)
}

test('canonicalizes `.mdx`/`.md` slugs with a 301 redirect', async () => {
	setup()
	// ...
})
```

This keeps the deduplication that a hook would give while keeping the setup
visible inside the test body, so the reader never has to ask what ran before
the first line. It is the single most portable idea in the suite.

Here: pytest's autouse fixture is the hook analogue, and the same preference
applies. A plain helper function called explicitly at the top of a test
reads better than an invisible autouse fixture, and it survives being read
in a diff.

### Lifecycle Hooks Appear Only to Undo Global Mutation
The eleven files using `afterEach` are not exceptions to the rule but
applications of a narrower one: a hook exists to restore something global
that a test mutated. The action test stubs the global `fetch`, so it
restores globals afterwards, and the countdown test installs fake timers, so
it restores real ones.

- [mark-as-read.test.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/app/routes/action/__tests__/mark-as-read.test.ts)

```ts
afterEach(() => {
	vi.unstubAllGlobals()
	vi.restoreAllMocks()
})
```

The same logic explains the harness itself. `tests/setup-backend.ts` uses
`beforeAll`, `afterEach` and `afterAll` freely, which looks like a direct
violation until one notices the purpose: those hooks manage the mock server
and reset mock state precisely so that no individual test file ever needs a
lifecycle hook of its own. Global invariants live in the harness; local
setup lives in the test body.

- [setup-backend.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/tests/setup-backend.ts)

### Test Names Are Declarative Sentences About the Subject
The naming formula is consistent across the 278 tests, and it is
`<subject> <verb phrase> <condition>` in the present tense and the third
person. The subject is normally the function under test. The word "should"
never appears.

Representative names, quoted verbatim:

1. `getEnv reads from process.env by default`
2. `getEnv cache distinguishes unset values from empty strings`
3. `getSocialMetas emits Open Graph tags with property, not name`
4. `sets all helmet-parity security headers`
5. `overwrites existing values for the same headers`
6. `resolves flat mdx files by stem match`
7. `does not resolve slugs whose dotted suffix is treated as an extension`
8. `late audio failure cannot overwrite transcription or metadata work`
9. `consumer releases its own lease before acknowledging a stale processing outcome`
10. `keeps anonymous homework rows for retry when a non-unique upsert fails`
11. `markAsRead swallows network TypeErrors so void callers stay quiet`
12. `rejects invalid slugs (400) before doing any work`

Three details are worth copying. Names four and five omit the subject
because a `describe` already supplies it, which is the labelling rule in
action. Names seven, eight and ten describe what must *not* happen, and
negative behaviour is stated as plainly as positive behaviour. Name eleven
appends the rationale after "so", which turns the test title into
documentation of why the behaviour exists at all.

Here: this formula transfers directly to pytest, where the test function
name plays the same role. `def test_get_env_reads_from_process_env_by_default`
is long, and length is the correct trade.

## Isolation and Boundaries

### One Mock Service Layer Serves Both Development and Tests
The mock layer is not a test fixture. It lives at `services/site/mocks`,
holds one module per external service, and each module exports an array of
MSW handlers that the aggregator spreads into a single list.

- [msw-handlers.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/mocks/msw-handlers.ts)

```ts
export const mswHandlers: Array<HttpHandler> = [
	...githubHandlers,
	...oauthHandlers,
	...transistorHandlers,
	// ...
]
```

The same layer runs during local development, because the dev script sets
`MOCKS=true`. Handlers branch on the environment: in development they check
connectivity and pass through to the real service when it is reachable,
while under test they always return a fixture. One layer therefore gives
offline development and deterministic tests from a single definition.

### The Offline Guarantee Is Mechanical, Not Aspirational
The stated principle is to write tests that could run offline. What enforces
it is one option on the MSW server, which turns any request to an unmocked
endpoint into a failure rather than a silent network call.

```ts
mswServer.listen({ onUnhandledRequest: 'error' })
```

This is the difference between a rule and a guarantee. A developer who adds
a new outbound call is told immediately, by a failing test, that the mock
layer needs a handler.

Here: the direct equivalent for a FastAPI backend calling out over `httpx`
is `respx` or `pytest-httpx`, both of which can be configured to raise on
unmatched requests. Configuring that strictness in `conftest.py` during
slice 2 costs one line and buys the same guarantee, which matters more once
the AI slices start calling the Anthropic API.

### Module Mocks Are Hoisted, Justified, and Imported After
The loader test shows the full recipe. Mock functions are created with
`vi.hoisted` so they exist before the module factory runs, `vi.mock` binds
them, every call carries a comment explaining why the mock is necessary, and
the subject under test is imported only after all the mocks are declared.

```ts
const mdxServerMocks = vi.hoisted(() => ({
	getMdxPage: vi.fn(),
	getBlogMdxListItems: vi.fn(),
}))

vi.mock('#app/utils/mdx.server.ts', () => mdxServerMocks)

// In Vitest, the Vite macro plugin isn't installed, so mock the macro helper.
vi.mock('vite-env-only/macros', () => ({
	serverOnly$: (fn: unknown) => fn,
}))

// Import after mocks so the route loader sees the mocked deps.
import { loader } from '../$slug.tsx'
```

The comment convention deserves emphasis, because a mock without a stated
reason becomes permanent. Each of the seven mocks in that file explains
itself in one line, and two of them document genuine environment traps
rather than design choices.

Here: this is the pattern this project should mostly avoid, and the
dependency-injection document explains why. FastAPI's
`app.dependency_overrides` replaces a dependency by injection rather than by
patching the module graph, which is both safer and easier to read. Reserve
`monkeypatch` for the cases injection cannot reach, and when you do reach for
it, copy the comment convention.

### Platform Globals Are Stubbed, Then Restored
Testing a client helper that calls `fetch` does not require a mock server.
The action test stubs the global directly, asserts the request it produced,
and restores it in `afterEach`.

```ts
const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 200 }))
vi.stubGlobal('fetch', fetchMock)
```

Here: `monkeypatch.setattr` is the Python analogue, and it undoes itself at
the end of the test without an explicit hook, which is one place where
pytest is simply better than Vitest.

## Cleanup

### Disposables Carry Their Own Teardown
Where cleanup is genuinely required, the codebase uses explicit resource
management rather than a hook. The environment helper returns an object
carrying `Symbol.dispose`, and a `using` declaration guarantees restoration
when the block exits, whether it exits normally or by throwing.

- [env-disposable.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/tests/env-disposable.ts)

```ts
export function setEnv(overrides: Record<string, string | undefined>) {
	const previous = new Map<string, string | undefined>()
	// ... apply overrides, remembering previous values
	return {
		[Symbol.dispose]() {
			// ... restore every previous value
		},
	}
}
```

Two conventions attach to this. A disposable is created only when there is
real cleanup to perform, since an object with an empty teardown is
ceremony. When the binding exists only for its side effect, it is named with
an `ignored` prefix so the unused-variable lint rule accepts it, which turns
a lint suppression into a readable signal of intent.

Here: this is the pattern Python has had for two decades. A
`contextlib.contextmanager` yielding inside `try`/`finally` gives identical
guarantees, and a pytest fixture that yields is the same mechanism with
automatic invocation. The per-test database rollback described in the
backend rules is exactly this shape.

## Fixtures

### Factories Return Ready-Made Objects Typed Against the Real Schema
The only data fixture in the harness is a function that builds a user with
faker, and its return type is derived from the actual database schema by
subtracting the columns the database generates.

- [fixtures/user.ts](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/tests/fixtures/user.ts)

```ts
export function createUser(): Omit<P.User, 'id' | 'createdAt' | 'updatedAt'> {
	// ... faker-generated fields
}
```

The type derivation is the important part, because a factory typed against
the real schema breaks at compile time when a column is added, whereas a
factory returning a hand-written object silently produces invalid data.
Note also what the factory does not do: it takes no arguments and offers no
override parameter, which keeps it honest about being a source of arbitrary
valid data rather than a way to construct specific scenarios. A test that
needs specific values assigns them itself.

Here: the same discipline in Python means a factory returning a Pydantic
model or a SQLAlchemy instance built from the real model class, so that a
schema change breaks the factory rather than the assertions.

## Assertion Craft

### Testing a Loader or an Action
This is the most transferable cluster for this project, since TanStack Start
loaders occupy the same architectural position. A loader is invoked directly
as a function with a constructed `Request` and a plain params object, and
the result is asserted as data.

```ts
const request = new Request('http://localhost/blog/my-post')
const params = { slug: 'my-post' }
const result = await loader({ request, params } as any)
```

Failures are thrown rather than returned, so there are two idioms for them.
The explicit one catches and inspects, which suits a redirect where the
status and the `Location` header both matter:

```ts
let thrown: unknown
try {
	await loader({ request, params } as any)
} catch (error: unknown) {
	thrown = error
}
expect(thrown).toBeInstanceOf(Response)
expect((thrown as Response).status).toBe(301)
expect((thrown as Response).headers.get('Location')).toBe('/blog/my-post')
```

The compact one asserts on the rejection directly, which suits a status
check:

```ts
await expect(loader({ request, params } as any)).rejects.toMatchObject({
	status: 400,
})
```

One framework detail is documented in the test itself and is worth
generalising: React Router version 7 throws a `DataWithResponseInit` object
rather than a `Response` when the loader uses its `data()` helper. The
transferable lesson is that you must know what your framework actually
throws, and a comment recording it saves the next reader the same
investigation.

Here: the FastAPI analogue is calling the route function directly for unit
tests and using `httpx.AsyncClient` for contract tests, which the backend
rules already mandate. The idiom that transfers exactly is
`pytest.raises(HTTPException)` with assertions on `status_code` and the
response headers, and the discipline of asserting the status, the body, and
the cache headers as three separate expectations.

### Assert the Work That Must Not Happen
The loader test asserts, in every case, which collaborators were *not*
called. A request that is rejected for an invalid slug must be rejected
before any database or content lookup occurs, and the test states that
directly.

```ts
await expect(loader({ request, params } as any)).rejects.toMatchObject({
	status: 400,
})
expect(mdxServerMocks.getMdxPage).not.toHaveBeenCalled()
expect(sessionServerMocks.getUser).not.toHaveBeenCalled()
expect(blogServerMocks.getBlogRecommendations).not.toHaveBeenCalled()
```

This looks like an implementation-detail assertion and is not one. The
contract of a validation guard is that it short-circuits, so the absence of
downstream work *is* the behaviour. The general rule this yields is useful:
a call-count assertion is legitimate when the contract concerns whether the
call happens, and illegitimate when it merely happens to describe how the
result was produced.

Here: this is the honest reconciliation with this project's own rule against
testing implementation details, and it belongs in the frontend rules as a
stated exception rather than as an unspoken one. The AI slices give it
immediate application, since "retrieval returned nothing, so the model was
never called" is exactly this shape of assertion.

### Derive Assertions from the Exported Constant
The header test could have hard-coded a list of header names and values.
Instead it imports the constant that the production code applies and
iterates it, so the test asserts the mechanism rather than duplicating the
data.

```ts
const headers = new Headers()
applySecurityHeaders(headers)
for (const [name, value] of Object.entries(SECURITY_HEADERS)) {
	expect(headers.get(name)).toBe(value)
}
```

The second test in the same file then pins two literal values, but only to
prove a different behaviour, namely that existing values are overwritten
rather than merged. The division is precise: the loop proves that everything
declared gets applied, and the literals prove the overwrite semantics.

### Regression Tests Prove the Hazard Before Proving the Guard
The most instructive small test in the suite carries a ticket reference in
its name and does something unusual. Before asserting that the wrapper
survives a malformed date, it asserts that the underlying library genuinely
breaks on that input.

```ts
test('getYearsTeaching avoids date-fns constructFrom Date.constructor path (KCD-100)', () => {
	const brokenDate = new Date('2026-07-28')
	Object.defineProperty(brokenDate, 'constructor', { value: undefined })
	expect(() => constructFrom(brokenDate, Date.now())).toThrow(/not a constructor/)

	expect(getYearsTeaching(brokenDate)).toBe(12)
})
```

Without the first assertion, the test would keep passing after a library
upgrade fixed the underlying bug, and nobody would learn that the workaround
had become unnecessary. Encoding the hazard makes the test tell you when the
workaround can be deleted, which is a property almost no regression test
has.

### Component Behaviour Is Tested Through a Probe, Not a Hook Renderer
The four browser tests share a shape. Rather than reaching for a
hook-testing utility, the countdown test defines a small component that
consumes the hook and renders its output, then asserts against the rendered
DOM.

- [use-countdown.test.browser.tsx](https://github.com/kentcdodds/kentcdodds.com/blob/ab96e5a7f86ecdf81cb73da2d343ca17a581edb2/services/site/app/components/hooks/__tests__/use-countdown.test.browser.tsx)

```tsx
function CountdownProbe({ endTimeMs, onSeconds }: Props) {
	const timeLeftMs = useCountdown(endTimeMs, 1000)
	const secondsLeft = Math.floor(timeLeftMs / 1000)
	React.useEffect(() => { onSeconds(secondsLeft) }, [onSeconds, secondsLeft])
	return <div data-testid="seconds-left">{secondsLeft}</div>
}
```

The assertions are then user-visible, and one of them is a genuine
performance contract rather than a value check, because the hook's whole
purpose is to avoid a rapid catch-up when a tab regains focus:

```ts
await expect.element(screen.getByTestId('seconds-left')).toHaveTextContent('65')
expect(seen.length).toBeLessThan(10)
```

What earned these four cases a real browser is also clear: all of them
depend on browser behaviour that no simulated environment reproduces
faithfully, meaning timer scheduling, `focus` and `visibilitychange` events,
and error boundaries.

## What Does Not Transfer

Four things in this suite are artefacts of its stack and would mislead if
copied uncritically.

1. The heavy use of `vi.mock` is a response to a module graph in which route
   modules import server-only code transitively. A FastAPI backend with
   `Depends` has a better answer, so copying the mocking density would import
   a workaround for a problem this project does not have.
2. The `vite-env-only/macros` mock and the `cache.server.ts` ordering
   requirement are Vite plugin artefacts with no analogue here.
3. The `DataWithResponseInit` assertion shape is specific to React Router
   version 7. The lesson generalises; the shape does not.
4. The mock layer's development-mode passthrough depends on the application
   being able to run against real third-party services, which is a property
   of that product rather than a universal design.

## Here: What to Adopt in EduSpace

The adoption list, in order of value.

1. **Explicit `setup()` over `beforeEach`, and over autouse fixtures.** This
   costs nothing and makes every test readable in isolation. It should be
   added to both rules files.
2. **The naming formula.** Subject, verb, condition, present tense, no
   "should", rationale after "so" when the behaviour is non-obvious. It
   applies unchanged to pytest function names.
3. **Strict unmatched-request failure.** Configure `respx` or `pytest-httpx`
   to raise on unmatched requests in slice 2, before the Anthropic calls
   arrive in slice 5.
4. **Factories typed against the real schema**, so a migration breaks the
   factory rather than the assertions.
5. **Asserting the work that must not happen**, recorded in the frontend
   rules as the stated exception to the implementation-detail prohibition.
6. **Regression tests that encode the hazard**, which suits this project's
   dependency on young libraries such as TanStack Start and Neon Auth,
   because it tells you when a workaround has become removable.
7. **The probe component instead of a hook renderer**, which keeps frontend
   assertions user-visible as the frontend rules already require.

Two findings should change the architecture plan's emphasis rather than its
rules. The 73-to-4 ratio suggests that the plan's lean pyramid is right but
that its centre of gravity belongs in fast Node and Python tests of extracted
functions, with browser tests reserved for behaviour a simulated environment
cannot reproduce. The harness pattern, in which global invariants live in
setup files so that individual tests need no hooks, is exactly what the
planned `conftest.py` should be, and stating it that way gives the fixture
work a clear design target.

Related documents: [dependency-injection.md](dependency-injection.md)
explains why injection beats module patching, and
[react-patterns.md](react-patterns.md) covers the component and hook
patterns these tests exercise.
