# JavaScript Reactivity Patterns Reference

This document collects the reactivity patterns that modern vanilla
JavaScript supports, following Chris Ferdinandi's article "Patterns for
Reactivity with Modern Vanilla JavaScript", which was fetched from
https://master.dev/blog/vanilla-javascript-reactivity/ on 2026-08-08. The
article defines reactivity plainly as doing something when data changes, and
it argues that understanding these mechanisms produces better performance
whatever framework sits on top. The prose below is paraphrased in original
wording, every example was written and checked for this document rather than
copied, and project-specific guidance is marked "Here:".

The scope here is reactivity specifically, because that is what the source
teaches. Other JavaScript patterns, such as module and composition idioms,
can join the reference set as their own document.

**Why this matters in a React project.** Nothing here is meant to be
hand-rolled in application code, since React, TanStack Query, and Effect
already implement these mechanisms. The value is diagnostic: each tool in
this stack is one of the patterns below, so recognizing the shape explains
the tool's behavior, its cost, and its failure modes. Every pattern also
illustrates absolute rule eleven, because each subscription, observer, and
animation frame owns a teardown that must actually run.

## Event-Based Reactivity

### Publish and Subscribe
A publisher emits named events and any number of subscribers listen without
either side holding a reference to the other, which makes this the most
loosely coupled of the patterns. The article notes that a naive
implementation offers no way to unsubscribe, so the version below returns a
teardown function from every registration.

```js
function createEmitter() {
  const channels = new Map();
  return {
    on(channel, listener) {
      const listeners = channels.get(channel) ?? new Set();
      listeners.add(listener);
      channels.set(channel, listeners);
      return () => listeners.delete(listener);
    },
    emit(channel, payload) {
      for (const listener of channels.get(channel) ?? []) listener(payload);
    },
  };
}
```

### Native Events with `CustomEvent` and `EventTarget`
The browser already ships a publish and subscribe system, so a class can
extend `EventTarget` and dispatch a `CustomEvent` whose `detail` carries the
payload. This removes the custom emitter entirely and gains the platform's
own listener management, including the `once` and `signal` options.

```js
class Cart extends EventTarget {
  #items = [];
  add(item) {
    this.#items.push(item);
    this.dispatchEvent(new CustomEvent("itemadded", { detail: item }));
  }
}

const cart = new Cart();
const controller = new AbortController();
cart.addEventListener("itemadded", (event) => render(event.detail), {
  signal: controller.signal,
});
controller.abort(); // one call removes every listener registered with this signal
```

### The Observer Pattern
The observer pattern resembles publish and subscribe but couples the two
sides deliberately: the subject holds references to its observers, each of
which implements an agreed method, and the subject can therefore detach them
individually. That coupling is the point, because the subject knows exactly
who is listening.

```js
class Subject {
  #observers = new Set();
  attach(observer) {
    this.#observers.add(observer);
  }
  detach(observer) {
    this.#observers.delete(observer);
  }
  notify(state) {
    for (const observer of this.#observers) observer.update(state);
  }
}
```

Here: this is precisely the contract behind React's `useSyncExternalStore`,
which asks for a subscribe function and a snapshot getter, so a component
becomes an observer of any external store that offers this shape.

## Property-Level Reactivity

### Proxies
A `Proxy` intercepts every property access and assignment on an object, so
one wrapper makes an entire object reactive regardless of how many keys it
has. The article prefers proxies over per-property definitions precisely
because they are far less verbose when several properties are involved.

```js
function reactive(target, onChange) {
  return new Proxy(target, {
    set(object, key, value, receiver) {
      const previous = Reflect.get(object, key, receiver);
      const applied = Reflect.set(object, key, value, receiver);
      if (applied && !Object.is(previous, value)) onChange(key, value, previous);
      return applied;
    },
  });
}
```

### Getters and Setters with `Object.defineProperty`
Defining an accessor pair for a single property achieves the same
interception without a wrapper object, which suits the case where exactly
one field needs to react. The cost is that every additional property repeats
the ceremony.

```js
function defineReactive(object, key, onChange) {
  let value = object[key];
  Object.defineProperty(object, key, {
    get: () => value,
    set(next) {
      if (Object.is(next, value)) return;
      const previous = value;
      value = next;
      onChange(next, previous);
    },
    enumerable: true,
    configurable: true,
  });
}
```

Here: this pair explains a generational difference between frameworks, since
Vue 2 built its reactivity on `Object.defineProperty` and Vue 3 rebuilt it
on `Proxy`, which is why Vue 2 could not detect a newly added property while
Vue 3 can.

## Asynchronous Reactivity

Subscribers that perform asynchronous work need the publisher to wait for
them, and `Promise.allSettled` is the correct primitive because it resolves
once every subscriber has finished whether or not some of them failed. Using
`Promise.all` instead would abandon the remaining subscribers on the first
rejection.

```js
class AsyncData {
  #subscribers = new Set();
  #value;

  constructor(value) {
    this.#value = value;
  }

  subscribe(subscriber) {
    this.#subscribers.add(subscriber);
    return () => this.#subscribers.delete(subscriber);
  }

  async set(next) {
    this.#value = next;
    const results = await Promise.allSettled(
      [...this.#subscribers].map((subscriber) => subscriber(next)),
    );
    return results.filter((result) => result.status === "rejected");
  }
}
```

## Stream-Based Reactivity

### Observables
An observable wraps a producer function that emits a sequence of values
through `next`, reports failure once through `error`, and finishes once
through `complete`, returning a teardown that stops the producer. The
protocol matters as much as the mechanism, since a stream that has errored
or completed must never emit again.

```js
function createObservable(producer) {
  return {
    subscribe(observer) {
      let closed = false;
      const teardown = producer({
        next: (value) => {
          if (!closed) observer.next?.(value);
        },
        error: (reason) => {
          if (closed) return;
          closed = true;
          observer.error?.(reason);
        },
        complete: () => {
          if (closed) return;
          closed = true;
          observer.complete?.();
        },
      });
      return () => {
        closed = true;
        teardown?.();
      };
    },
  };
}
```

Here: this is the conceptual ancestor of Effect, whose programs likewise
describe a computation that succeeds, fails with a typed error, or is
interrupted, and which likewise does nothing until it is run.

## Fine-Grained Reactivity with Signals

A signal stores a value and the set of computations that read it, and the
tracking happens automatically because an effect pushes itself onto a
context stack before running, so any signal read during that run records the
effect as a dependency. Writing a new value then re-runs exactly those
dependent computations and nothing else, which is why the model is called
fine-grained. This is the mechanism behind SolidJS.

```js
const observerStack = [];

function createSignal(initial) {
  let value = initial;
  const subscribers = new Set();

  const read = () => {
    const running = observerStack.at(-1);
    if (running) subscribers.add(running);
    return value;
  };

  const write = (next) => {
    if (Object.is(next, value)) return;
    value = next;
    for (const run of [...subscribers]) run();
  };

  return [read, write];
}

function createEffect(callback) {
  const run = () => {
    observerStack.push(run);
    try {
      callback();
    } finally {
      observerStack.pop();
    }
  };
  run();
}
```

A computed value needs no new machinery, because it is an effect that writes
its result into a signal of its own.

```js
function createComputed(compute) {
  const [read, write] = createSignal(undefined);
  createEffect(() => write(compute()));
  return read;
}
```

Here: React deliberately does not use this model, and the difference
explains a great deal. Signals subscribe at the value level, so a change
updates only the computations that read it, whereas React re-runs a
component and reconciles the result. That is exactly why React needs
`useTransition` and `useDeferredValue`, which schedule and interrupt
re-render work, while a signal-based framework has less work to schedule in
the first place. The document on
[React patterns](react-patterns.md) covers those hooks.

## Rendering Reactivity

### String Templates
A render function returns an HTML string and the container's `innerHTML` is
replaced, which is the simplest possible rendering strategy. The article
states its cost bluntly, namely that the entire DOM is destroyed on every
render, which discards focus, scroll position, text selection, and any
listener attached directly to the replaced nodes. Libraries such as
`lit-html` exist to patch only what changed.

```js
const renderList = (items) =>
  `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;

root.innerHTML = renderList(state.items);
```

### Observing the DOM with `MutationObserver`
A `MutationObserver` reacts to changes in the document itself, which is
useful when the change originates outside your own code, such as in a third
party widget.

```js
const observer = new MutationObserver((records) => {
  for (const record of records) {
    if (record.type === "attributes") sync(record.target, record.attributeName);
  }
});
observer.observe(element, { attributes: true, attributeOldValue: true });
// observer.disconnect() when the owner is torn down
```

### Web Components and `attributeChangedCallback`
A custom element declares which attributes it watches and receives a
callback whenever one of them changes, so the platform provides the
reactivity without any observer of your own.

```js
class CounterBadge extends HTMLElement {
  static observedAttributes = ["count"];

  attributeChangedCallback(name, previous, next) {
    if (name === "count" && previous !== next) this.textContent = next ?? "0";
  }
}

customElements.define("counter-badge", CounterBadge);
```

One caveat about the source is worth recording: a commenter on the article
identified mistakes in its Web Components example, specifically a mismatched
attribute name and selector, so the version above was written and checked
independently rather than adapted.

## Browser-Driven Reactivity

### `IntersectionObserver`
Reacting to an element entering the viewport belongs to the browser rather
than to a scroll handler, because the observer reports intersection changes
without running code on every scroll event.

```js
const observer = new IntersectionObserver(
  (entries) => {
    for (const entry of entries) {
      entry.target.classList.toggle("is-visible", entry.isIntersecting);
    }
  },
  { threshold: 0.25 },
);
```

### `requestAnimationFrame`
A loop driven by `requestAnimationFrame` runs once per repaint and receives a
timestamp, which suits game loops and continuous rendering. The returned
handle exists so the loop can be cancelled, and failing to cancel it is a
textbook resource leak.

```js
let frame = requestAnimationFrame(function loop(timestamp) {
  update(timestamp);
  frame = requestAnimationFrame(loop);
});
// cancelAnimationFrame(frame) on teardown
```

### The Web Animations API
An animation created through `element.animate` is an object with playback
state, so it can be paused, reversed, or scrubbed relative to its current
position, which a CSS-only animation cannot offer.

```js
const animation = element.animate([{ opacity: 0 }, { opacity: 1 }], {
  duration: 300,
  fill: "both",
});
animation.pause();
animation.currentTime = 150;
```

## CSS Reactivity

Custom properties are readable and writable from JavaScript, and `calc()`
derives further values from them, so a single property assignment can drive
an arbitrary amount of styling without touching class names or inline
styles. The recalculation happens in the engine rather than in your code.

```js
element.style.setProperty("--progress", String(ratio));
```

```css
.bar {
  width: calc(var(--progress) * 100%);
}
```

The document on [CSS fundamentals](css-fundamentals.md) covers custom
properties and `calc()` in their own right.

## Choosing Among the Patterns

| Pattern | Coupling | Reach for it when |
| --- | --- | --- |
| Publish and subscribe | Loose | Unrelated parts of an application must react to an event |
| `EventTarget` and `CustomEvent` | Loose | The same need arises and the platform's own system suffices |
| Observer | Tight | The subject must know and manage its listeners |
| `Proxy` | Structural | A whole object should react without per-key ceremony |
| `Object.defineProperty` | Structural | Exactly one property needs interception |
| `Promise.allSettled` publisher | Loose | Subscribers do asynchronous work and must all finish |
| Observable | Loose | Values arrive as a sequence that can fail or complete |
| Signal | Fine-grained | Only the computations that read a value should re-run |
| `MutationObserver` | External | The change originates outside your own code |
| `IntersectionObserver` | External | Visibility rather than data drives the reaction |

Here: in this project these choices are already made by the stack, so the
table serves as a reading aid. TanStack Query is a subscription cache keyed
by query key, React components are observers of it, Effect models the
stream protocol with typed errors, and the browser observers remain
available for the genuine DOM integrations that the frontend rules identify
as the legitimate remaining use of `useEffect`.
