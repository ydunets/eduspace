# Dependency Injection Reference

This document collects the dependency injection patterns used on the
frontend and in the two dominant Node.js backend frameworks, and it compares
them with the mechanism this project actually uses. The sources were
gathered on 2026-08-08: the Fastify decorators and plugins references and
the Angular dependency injection guide were fetched directly from
https://fastify.dev/docs/latest/Reference/Decorators/,
https://fastify.dev/docs/latest/Reference/Plugins/, and
https://angular.dev/guide/di, while the NestJS material came through
context7 from the official documentation repository at
https://github.com/nestjs/docs.nestjs.com, because the NestJS site renders
its content with JavaScript and therefore returns nothing to a plain fetch.
The prose is paraphrased in original wording, every example was written for
this document, and project-specific guidance is marked "Here:".

**Scope note.** Fastify and NestJS are not part of this stack, which uses
FastAPI on the backend. They appear here as comparison, because the three
models they represent (a registry with scoping, a full inversion of control
container, and function-level injection) cover the whole design space, and
recognizing which model a framework implements explains its behavior
immediately.

## The Principle

Dependency injection means that a unit of code receives what it needs
instead of constructing it, which inverts the direction of control: the
caller decides what the callee depends on. The Angular guide states the
three benefits plainly, namely maintainability through a clear separation of
concerns, scalability through reusable modular functionality, and
testability through substituting test doubles for real implementations.

The pattern needs no framework at all, and the contrast below is the entire
idea.

```ts
// Without injection the function builds its own dependency, so a test cannot
// reach it and every caller inherits the same database.
async function listCourses() {
  const database = new PostgresClient(process.env.DATABASE_URL);
  return database.query("select * from courses");
}

// With injection the dependency arrives as a parameter, so production passes
// the real client and a test passes a fake one.
async function listCourses(database: Database) {
  return database.query("select * from courses");
}
```

Here: this connects two of the absolute rules directly. Rule eight asks that
a function do one thing, and injection is what makes that achievable, since
a function that receives its session is no longer responsible for creating
one. Rule seven asks that abstractions solve a stated problem, which is why
the frameworks below should be read as answers to a scaling problem rather
than as a default starting point.

## Frontend Dependency Injection

### Props as Manual Injection
Passing a dependency down as a prop is dependency injection in its simplest
form, and it should be exhausted before anything more elaborate is
considered. The component receives its collaborator and therefore accepts a
substitute in a test without any container.

### React Context as a Lookup by Token
React context behaves as a minimal injector: the context object serves as
the token, the provider registers a value for a subtree, and `useContext`
resolves the nearest value by tree position. That last property makes the
mechanism hierarchical, exactly as Angular's injectors are, because a nested
provider overrides an outer one for its own subtree.

The idiomatic form pairs the context with an accessor hook that fails loudly
when no provider is present, which converts a silent `null` into an
immediate and legible error.

```tsx
const ApiClientContext = createContext<ApiClient | null>(null);

export function useApiClient(): ApiClient {
  const client = useContext(ApiClientContext);
  if (client === null) {
    throw new Error("useApiClient must be used inside an ApiClientProvider");
  }
  return client;
}

// A test supplies a different implementation at the boundary.
render(
  <ApiClientContext value={fakeApiClient}>
    <CourseList />
  </ApiClientContext>,
);
```

Here: the caution from the React patterns document still applies, since the
official guidance is to pass props first and to extract components that
accept `children` second, reaching for context only when those fail. A
context used purely to inject a service at the application root is a
legitimate case, whereas a context used to avoid threading two props is not.

### Angular's Injector Model
Angular is the frontend framework that implements dependency injection
properly, and its vocabulary is worth knowing because NestJS borrowed it
wholesale. A class marked `@Injectable` becomes available through an
injector, the `inject` function requests dependencies inside any injection
context including class field initializers and constructors, and an
`InjectionToken` identifies a dependency that is not a class, such as a
configuration string. Injectors form a hierarchy, so a dependency resolves
at the nearest level that provides it.

```ts
export const API_BASE_URL = new InjectionToken<string>("API_BASE_URL");

@Injectable({ providedIn: "root" })
export class CourseService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = inject(API_BASE_URL);
}
```

## Fastify: Decoration with Encapsulated Scopes

Fastify does not ship an inversion of control container. It offers a
registry, `decorate`, which attaches a value to the server instance, and it
scopes that registry through the plugin system. Calling the pattern
dependency injection is therefore a simplification, because nothing resolves
a dependency graph; what Fastify provides is a service locator whose
visibility is controlled by encapsulation.

### Decorators
A decorated value becomes available on the instance and, within route
handlers written as ordinary functions, on `this`. The optional third
argument declares the decorators that this one depends upon, and the
documentation is explicit that the check runs before the server boots rather
than at runtime, so a missing dependency fails at startup.

```ts
fastify.decorate("database", createDatabase(config));
fastify.decorate("courseRepository", createCourseRepository(fastify.database), [
  "database",
]);

fastify.get("/courses", async function handler() {
  return this.courseRepository.findAll();
});
```

Request and reply decorators follow a stricter rule. The API rejects
reference types and requires synchronous values, because a shared object
would leak state between requests, which is a security concern rather than a
stylistic one. The documented practice is to declare a value-type default
and to populate it in a hook.

```ts
fastify.decorateRequest("user", null);

fastify.addHook("preHandler", async (request) => {
  request.user = await authenticate(request);
});
```

### Plugins and Encapsulation
Registering a plugin creates a new scope, so decorations made inside it
reach that plugin's descendants but never its ancestors, and the resulting
structure is a directed acyclic graph. Encapsulation is what prevents two
independently written plugins from colliding in one namespace, and
redefining a decorator under the same name inside one context throws,
although a plugin may legitimately override an inherited decorator within
its own isolated scope.

```ts
await fastify.register(async (instance) => {
  instance.decorate("cache", createCache());
  instance.get("/cached", async () => instance.cache.get("key"));
});

// fastify.cache is undefined out here, because the scope contained it.
```

When a plugin exists precisely to share something upward, wrapping it in
`fastify-plugin` suppresses the new scope so the decoration propagates to
the parent context. The documentation recommends this wrapper over the
`skip-override` symbol because it also carries version compatibility
checks.

```ts
import fp from "fastify-plugin";

export default fp(async (instance) => {
  instance.decorate("database", await createDatabase());
});
```

## NestJS: A Full Inversion of Control Container

NestJS implements the container model, and its documentation reduces the
process to three steps: a class is declared a provider with `@Injectable`,
a consumer requests it through a constructor parameter, and the provider is
registered in a module, which associates a token with an implementation so
the container can resolve the graph.

```ts
@Injectable()
export class CoursesService {
  findAll(): Course[] {
    return this.courses;
  }
}

@Controller("courses")
export class CoursesController {
  constructor(private readonly coursesService: CoursesService) {}

  @Get()
  findAll(): Course[] {
    return this.coursesService.findAll();
  }
}

@Module({
  controllers: [CoursesController],
  providers: [CoursesService],
})
export class CoursesModule {}
```

### Custom Providers and Tokens
When the token is a class, the class itself identifies the dependency. When
it is not, because the dependency is an interface, a configuration value, or
a third party object, an explicit token is required and the consumer marks
the parameter with `@Inject`. Interfaces cannot serve as tokens, since
TypeScript erases them at runtime, so a `Symbol` or string stands in.

Four provider forms cover the cases. The `useValue` form supplies a constant
or a mock, `useClass` binds a token to an implementation, `useFactory`
constructs the value at runtime and receives its own dependencies through an
`inject` array that may mark entries optional, and `useExisting` creates an
alias that resolves to the same singleton instance.

```ts
export interface LoggerService {
  log(message: string): void;
}

export const LOGGER_SERVICE = Symbol("LOGGER_SERVICE");

@Module({
  providers: [
    { provide: LOGGER_SERVICE, useClass: PinoLoggerService },
    { provide: "CONFIG", useValue: loadConfig() },
    {
      provide: "CONNECTION",
      useFactory: (options: OptionsProvider) =>
        new DatabaseConnection(options.get()),
      inject: [OptionsProvider],
    },
    { provide: "AliasedLogger", useExisting: LOGGER_SERVICE },
  ],
})
export class AppModule {}

@Injectable()
export class CoursesService {
  constructor(
    @Inject(LOGGER_SERVICE) private readonly logger: LoggerService,
  ) {}
}
```

### Injection Scopes
Three scopes exist. The default is a singleton, which the documentation
recommends for most cases because one instance is initialized at startup and
then cached across every request. The `REQUEST` scope creates an instance
per incoming request and discards it when the request ends, and the
`TRANSIENT` scope gives every consumer its own instance.

```ts
@Injectable({ scope: Scope.REQUEST })
export class RequestContextService {}
```

The consequence worth remembering is that request scope bubbles up the
injection chain: any provider or controller that depends on a
request-scoped provider becomes request-scoped itself, so a single such
dependency can quietly convert a large part of the graph from cached
singletons into per-request construction, with the performance cost that
implies.

## FastAPI: Function-Level Injection

This project's backend takes a third approach in which the dependency is a
function rather than a registered class, and `Depends` resolves it per
request. Generator dependencies additionally guarantee teardown, which is
why the session dependency closes reliably and satisfies the resource rule.

```python
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


@router.get("/courses")
async def list_courses(
    session: AsyncSession = Depends(get_session),
) -> list[CourseRead]:
    return await course_service.list_all(session)
```

Here: this is the mechanism the backend rules already mandate, since
resources reach handlers through `Depends` with generator functions and no
module-level global state exists. It offers no container and no tokens,
because the function is the token, and it caches a dependency within a
single request so two parameters requesting the same dependency receive the
same object.

## Comparison

| Framework | Model | Identifier | Scoping | Registration |
| --- | --- | --- | --- | --- |
| React context | Hierarchical lookup | The context object | The provider's subtree | Rendering a provider |
| Angular | Hierarchical injectors | Class or `InjectionToken` | Root, module, or component | `providedIn` or a providers array |
| Fastify | Registry with encapsulation | The decorator's name | The plugin scope, a directed acyclic graph | `decorate` inside a plugin |
| NestJS | Inversion of control container | Class, string, or symbol | Singleton, request, or transient | A module's providers array |
| FastAPI | Function-level resolution | The dependency function | Per request, cached within it | The parameter default |

## When Injection Earns Its Place

Injection pays for itself as soon as a collaborator crosses a process
boundary, because a database, an HTTP client, a clock, or a random source is
exactly what a test needs to replace. It also pays when one implementation
must vary by environment, since the composition root then holds the only
code that knows which implementation is real.

The testing consequence is examined in
[testing-patterns.md](testing-patterns.md), where a codebase without an
injection container ends up mocking modules heavily to achieve what
`Depends` gives this project for free.

It does not pay when the dependency is a pure function with no state and no
input and output, because importing it directly is simpler and equally
testable. A container in particular is a scaling answer, and the
documentation of every framework above assumes an application large enough
for the registration ceremony to cost less than the coupling it removes.

Here: this project should keep injecting through the mechanisms it already
has, meaning `Depends` on the backend and props with a small number of
contexts on the frontend, and should not import a container library. The
test fixtures described in the architecture plan are the direct beneficiary,
since overriding the session dependency is what makes a per-test rollback
possible.
