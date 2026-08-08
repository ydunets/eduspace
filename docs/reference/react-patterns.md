# React Patterns Reference

This document collects the React patterns taught by three sources: the
official documentation at https://react.dev (the Learn overview, the effects
guidance, the reducer, context, and custom-hook pages, and the reference
pages for the concurrent hooks were fetched on 2026-08-08), Steve Kinney's
React and TypeScript labs at
https://github.com/stevekinney/react-typescript-labs, and Brian Holt's
Intermediate React v6 course at https://intermediate-react-v6.holt.courses
(the course outline and the three concept lessons on transitions, optimistic
values, and deferred values were fetched the same day). All prose is
paraphrased in original wording, every code example is written for this
document rather than copied, and project-specific guidance is marked
"Here:".

**Project guardrail.** As with the pattern and refactoring catalogs, a
pattern is applied only when it solves a stated problem. The frontend rules
in `.claude/rules/code-rules-frontend.md` remain in force: data enters
routes through loaders, components do not fetch, and Effect (the library)
stays inside the API client seam.

## Foundational Component Patterns

### Single Source of Truth and Lifting State Up
Every distinct piece of state lives in exactly one component, and when two
components need the same state, the state moves up to their closest common
parent, which passes it down along with its updater. Props flow downward,
and intent flows upward through handler props. This pattern is the default
answer to shared state, and context is not.

Example:
```tsx
function FilterableList({ items }: { items: string[] }) {
  const [query, setQuery] = useState("");
  const visible = items.filter((item) => item.includes(query));
  return (
    <>
      <SearchInput value={query} onChange={setQuery} />
      <ResultList items={visible} />
    </>
  );
}
```

Source: https://react.dev/learn/sharing-state-between-components

### Composition with `children`
A component that only forwards props downward can often be dissolved by
letting the parent assemble the tree and pass finished elements as
`children`. The intermediate layers stop knowing about data they never use,
which removes most prop drilling before context is ever considered.

Example:
```tsx
function Layout({ sidebar, children }: { sidebar: ReactNode; children: ReactNode }) {
  return (
    <div className="layout">
      <aside>{sidebar}</aside>
      <main>{children}</main>
    </div>
  );
}
```

Source: https://react.dev/learn/passing-data-deeply-with-context (listed
there as the alternative to try before context)

### Controlled Components
A form input becomes controlled when React state is its single source of
truth: the component renders the value from state and updates that state in
the change handler. The input can then be validated, transformed, or reset
from one place.

Example:
```tsx
function EmailField() {
  const [email, setEmail] = useState("");
  return <input value={email} onChange={(event) => setEmail(event.target.value)} />;
}
```

Here: transition updates must never drive a controlled input's value, since
the documentation is explicit that text inputs require synchronous updates.

Source: https://react.dev/learn (state and event handling sections)

### State Reset with the `key` Prop
Passing a changing value as `key` tells React to treat the subtree as a new
component instance, which discards all of its state at once. This replaces
the fragile pattern of resetting individual state variables in an Effect
when a prop changes.

Example:
```tsx
<ProfilePage key={userId} userId={userId} />
```

Source: https://react.dev/learn/you-might-not-need-an-effect (case four)

## State Architecture Patterns

### The Reducer Pattern (`useReducer`)
When a component accumulates many event handlers that each update state
differently, the update logic moves into a single pure reducer function,
and the handlers dispatch actions that describe user intent. The reducer
separates what happened from how state changes, every action becomes
loggable, and the reducer tests in isolation as a pure function. The
documentation stresses that actions should describe intent, such as
`reset_form`, rather than granular field assignments, and that reducers
must stay free of side effects.

Example:
```tsx
type Action = { type: "added"; text: string } | { type: "removed"; id: number };

function tasksReducer(tasks: Task[], action: Action): Task[] {
  switch (action.type) {
    case "added":
      return [...tasks, { id: nextId(), text: action.text, done: false }];
    case "removed":
      return tasks.filter((task) => task.id !== action.id);
  }
}

const [tasks, dispatch] = useReducer(tasksReducer, initialTasks);
```

Source: https://react.dev/learn/extracting-state-logic-into-a-reducer

### The Context Pattern (`createContext` and `useContext`)
Context lets a parent provide a value to any descendant without threading
props through the layers between them. The documentation is emphatic about
order: pass props first, extract components and pass `children` second, and
reach for context only when those fail. Its legitimate use cases are
theming, the current user, routing state, and large state combined with a
reducer.

Example:
```tsx
const ThemeContext = createContext<"light" | "dark">("light");

function Toolbar() {
  const theme = useContext(ThemeContext);
  return <div className={`toolbar-${theme}`} />;
}

<ThemeContext value="dark">
  <Toolbar />
</ThemeContext>
```

Here: TanStack Router and Query already provide their own contexts, and the
session state in this project arrives through loaders, so a hand-rolled
context should be rare. The one recurring exception is supplying a service
such as the API client, which is context used as dependency injection and is
covered in [dependency-injection.md](dependency-injection.md).

Source: https://react.dev/learn/passing-data-deeply-with-context

### Custom Hooks
A custom hook extracts stateful logic into a reusable function whose name
starts with `use`. The crucial distinction is that custom hooks share
logic, not state: every call site gets its own independent state, so
components that must share the state itself still lift it up. The
documentation advises naming hooks after concrete use cases such as
`useChatRoom` rather than abstract lifecycles such as `useMount`, and it
notes that a function that calls no hooks should not carry the `use`
prefix.

Example:
```tsx
function useOnlineStatus(): boolean {
  const [isOnline, setIsOnline] = useState(true);
  useEffect(() => {
    const on = () => setIsOnline(true);
    const off = () => setIsOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);
  return isOnline;
}
```

Source: https://react.dev/learn/reusing-logic-with-custom-hooks

## Effects Discipline

### You Might Not Need an Effect
The core principle is that Effects exist to synchronize with external
systems, and code that involves no external system should not use one. The
documentation enumerates the recurring misuses, and each has a cheaper
correct form:

1. Data derived from props or state is calculated during rendering, not
   mirrored into state by an Effect.
2. Logic that responds to a user action belongs in the event handler, where
   the code still knows what the user did; this covers notifications, POST
   requests triggered by submission, and logic shared between handlers.
3. Expensive calculations are cached with `useMemo` instead of being
   recomputed into state.
4. State that must reset when a prop changes is reset by passing that prop
   as `key`.
5. Chains of Effects that update state to trigger one another are collapsed
   into a single event handler that computes the next state in one pass.
6. A child notifying its parent calls the parent's handler inside the same
   event, and a child passing fetched data upward is inverted so the parent
   fetches and passes down, keeping data flow unidirectional.

Effects remain correct for genuine synchronization: browser APIs, non-React
widgets, subscriptions (preferably through `useSyncExternalStore`), and
fetching that is tied to the component being visible, with cleanup against
race conditions.

Example of the first case:
```tsx
const fullName = `${firstName} ${lastName}`; // computed in render, no Effect
```

Here: because loaders own data fetching in this project, a `useEffect` that
fetches is a code smell in review; the legitimate Effects that remain are
subscriptions and DOM-level integrations.

Source: https://react.dev/learn/you-might-not-need-an-effect

### Memoized Derivations (`useMemo`)
A calculation that is genuinely expensive is wrapped in `useMemo` so it
re-runs only when its inputs change. The pattern complements the previous
one: derive first, and memoize only when profiling or obvious cost says so.

Example:
```tsx
const visibleTodos = useMemo(() => filterTodos(todos, filter), [todos, filter]);
```

Source: https://react.dev/learn/you-might-not-need-an-effect (case three)

## Concurrent UI Patterns

React schedules and interrupts re-render work rather than subscribing at the
value level, which is why the hooks below exist at all. The comparison with
the signal model that SolidJS and Vue use is drawn in
[javascript-reactivity-patterns.md](javascript-reactivity-patterns.md).

### Transitions (`useTransition`)
A transition marks a state update as non-blocking, so React keeps the
current UI interactive while the new UI renders in the background, and the
returned `isPending` flag drives inline feedback. Holt's course motivates
the pattern with a slow sports-scores application: without transitions the
interface freezes on every selection, while with them the user can correct
a mis-click immediately. The documented caveats matter: updates after an
`await` need their own `startTransition` wrapper, controlled text inputs
cannot be driven by transitions, and out-of-order responses call for
`useActionState` or form actions instead.

Example:
```tsx
const [isPending, startTransition] = useTransition();

function selectTeam(team: string) {
  startTransition(() => setSelectedTeam(team));
}

return <div className={isPending ? "dimmed" : ""}>{scores}</div>;
```

Sources: https://react.dev/reference/react/useTransition and
https://intermediate-react-v6.holt.courses/lessons/transitions/what-are-transitions

### Deferred Values (`useDeferredValue`)
`useDeferredValue` returns a version of a value that lags behind the real
one, so urgent updates such as typing render immediately while the
expensive part of the UI catches up in an interruptible background render.
It differs from debouncing in that there is no fixed delay: the deferral
adapts to device speed, which is exactly the device-aware behavior Holt's
lesson calls very hard to build by hand. The optimization only pays when
the slow subtree is wrapped in `memo`, since otherwise it re-renders with
every keystroke anyway.

Example:
```tsx
const [query, setQuery] = useState("");
const deferredQuery = useDeferredValue(query);

return (
  <>
    <input value={query} onChange={(event) => setQuery(event.target.value)} />
    <SlowResults query={deferredQuery} /> {/* SlowResults is wrapped in memo */}
  </>
);
```

Sources: https://react.dev/reference/react/useDeferredValue and
https://intermediate-react-v6.holt.courses/lessons/deferred-values/what-are-deferred-values

### Optimistic Updates (`useOptimistic`)
`useOptimistic` shows the expected result of an action immediately, while
the real request runs, and it reverts automatically to the base value when
the action completes or fails. Holt's lesson uses the messaging-app
analogy: the message appears in the log before the server confirms it,
matching the user's mental model. The setter must be called inside a
transition or action, and when concurrent changes to the base state are
possible, the reducer form lets React recompute the optimistic state
against fresh data.

Example:
```tsx
const [optimisticTodos, addOptimistic] = useOptimistic(
  todos,
  (current, newTodo: Todo) => [...current, newTodo],
);

async function handleAdd(todo: Todo) {
  startTransition(async () => {
    addOptimistic(todo);
    await api.createTodo(todo);
  });
}
```

Sources: https://react.dev/reference/react/useOptimistic and
https://intermediate-react-v6.holt.courses/lessons/optimistic-values/what-are-optimistic-values

### Form Actions and `useActionState`
`useActionState` wraps an async action with state management: it returns
the latest result, a dispatch function that plugs into a form's `action`
prop, and a pending flag. Actions queue sequentially, each receiving the
previous state, which is precisely the ordering guarantee raw transitions
lack. The documentation warns that a thrown error cancels queued actions,
so failures should be returned as state, and it positions the hook for form
submission and mutations rather than pure UI state.

Example:
```tsx
async function submit(previous: FormState, formData: FormData): Promise<FormState> {
  try {
    await api.register(formData);
    return { status: "success" };
  } catch (error) {
    return { status: "error", message: describe(error) };
  }
}

function SignupForm() {
  const [state, formAction, isPending] = useActionState(submit, { status: "idle" });
  return (
    <form action={formAction}>
      <input name="email" />
      <button disabled={isPending}>Sign up</button>
      {state.status === "error" && <p role="alert">{state.message}</p>}
    </form>
  );
}
```

Here: mutations in this project still travel through the Effect-based API
client, so the action body calls that client; the hook supplies ordering,
pending state, and form wiring around it.

Source: https://react.dev/reference/react/useActionState

## Render Modes and Server Components

Holt's course walks through the four render modes as a progression:
client-side rendering ships an empty shell and renders everything in the
browser; static site generation renders HTML at build time; server-side
rendering renders HTML per request and hydrates it; and React Server
Components run some components only on the server, sending their output
without their JavaScript, with server actions carrying mutations back. The
course builds RSCs first without a framework and then with Next.js, and it
closes the topic with their limitations.

Here: TanStack Start is a server-side rendering framework with client
components, not an RSC framework, so this project uses the SSR mode with
loaders fetching on the server; the RSC section is context for reading the
wider ecosystem rather than an available tool here.

Source: https://intermediate-react-v6.holt.courses/ (sections two through
four)

## TypeScript Patterns for React

Steve Kinney's labs repository packages its lessons as runnable examples
(`accident-counter`, `daily-closure`, `grand-plans`, `name-tag`,
`typing-children`, `utility-belt`) exposed through Storybook and a CLI
menu. The recurring patterns they exercise are the ones this project's
frontend rules already assume:

1. Props are typed with explicit interfaces, and unions of literal types
   model props that accept a closed set of values.
2. `children` is typed as `ReactNode` for arbitrary content, or more
   narrowly when a component genuinely accepts only specific elements,
   which the `typing-children` lab explores.
3. State setters and reducers infer from the initial value, and
   discriminated unions type reducer actions so the switch narrows
   automatically, as in the reducer example earlier in this document.
4. TypeScript's utility types (`Partial`, `Pick`, `Omit`,
   `ComponentProps`) derive prop types from existing ones instead of
   duplicating them, which the `utility-belt` lab covers.

Example:
```tsx
type ButtonProps = ComponentProps<"button"> & { variant: "primary" | "ghost" };

function Button({ variant, ...rest }: ButtonProps) {
  return <button data-variant={variant} {...rest} />;
}
```

Source: https://github.com/stevekinney/react-typescript-labs

The TypeScript patterns that are specific to TanStack Query (inference from
`queryFn`, status-flag narrowing, the `Register` augmentation, the
`queryOptions` and `mutationOptions` factories, and `skipToken`) live in
their own document,
[tanstack-query-typescript.md](tanstack-query-typescript.md).
