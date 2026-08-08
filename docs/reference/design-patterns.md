# Design Patterns Reference

This document covers the 22 classic (GoF) patterns as catalogued by
refactoring.guru. The catalog page and all 22 individual pattern pages were
fetched on 2026-08-08, and each entry below covers the substance of that
page's "Pros and Cons" section in paraphrased, original wording.
Project-specific guidance is marked "Here:". The full treatments are at
https://refactoring.guru/design-patterns/catalog

Each entry also links to the official RefactoringGuru example
implementations in TypeScript and Python, and those per-entry links point at
GitHub, so they resolve for every reader. Local copies of both example sets
sit under `docs/reference/examples/`, but that folder is excluded from
version control, because RefactoringGuru licenses the source under CC
BY-NC-ND 4.0, and the NonCommercial and NoDerivatives terms are incompatible
with redistribution through a public repository. The two commands that
restore the folder are recorded in [../README.md](../README.md).

**Project guardrail.** Under this repository's absolute rules, a pattern is
introduced only when it solves a stated problem, and never speculatively.
Python and TypeScript absorb several patterns natively: a module is usually
a sufficient Singleton, a first-class function replaces most Strategy and
Command classes, FastAPI's `Depends` already provides dependency injection,
Python decorators cover many Decorator use cases, and generators cover
Iterator. The class-based form should be reached for only when the language
idiom stops being enough.

## Creational Patterns

### [Factory Method](https://refactoring.guru/design-patterns/factory-method)
A creator defers the decision of which concrete class to instantiate to its
subclasses or to a parameterized function.

Strengths:
- The creator and the concrete products remain loosely coupled.
- The product creation code gathers in a single place, which makes the
  program easier to maintain and honors the single responsibility principle.
- New product types can be introduced without breaking existing client code,
  in line with the open/closed principle.

Costs:
- The pattern requires a family of new subclasses, so the implementation
  grows considerably more complex; it fits most naturally where a creator
  hierarchy already exists rather than being built for the occasion.

Example: Runnable implementations are available in TypeScript at
[src/FactoryMethod](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/FactoryMethod) and in Python at
[src/FactoryMethod](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/FactoryMethod).

### [Abstract Factory](https://refactoring.guru/design-patterns/abstract-factory)
A single interface produces whole families of related objects that must be
used together.

Strengths:
- Products obtained from one factory are guaranteed to be mutually
  compatible.
- Client code avoids coupling to concrete product classes.
- Creation logic is consolidated in one dedicated place, which satisfies the
  single responsibility principle.
- New product variants can be added without modifying client code, which
  satisfies the open/closed principle.

Costs:
- The pattern introduces many new interfaces and classes, so it can leave a
  simple problem more complicated than it found it.

Example: Runnable implementations are available in TypeScript at
[src/AbstractFactory](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/AbstractFactory) and in Python at
[src/AbstractFactory](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/AbstractFactory).

### [Builder](https://refactoring.guru/design-patterns/builder)
The construction of a complex object proceeds step by step, and the
construction recipe is separated from the final representation.

Strengths:
- Objects are assembled incrementally, and the steps can be deferred,
  reordered, or run recursively.
- The same construction sequence can be reused to build different
  representations.
- Complex assembly logic stays out of the product's business logic, in line
  with the single responsibility principle.

Costs:
- Overall complexity rises because the pattern adds several new classes.
- Here: the pattern is frequently redundant in this stack, because Python
  offers keyword arguments and dataclasses while TypeScript offers object
  literals.

Example: Runnable implementations are available in TypeScript at
[src/Builder](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Builder) and in Python at
[src/Builder](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Builder).

### [Prototype](https://refactoring.guru/design-patterns/prototype)
New objects are produced by cloning a configured instance rather than by
instantiating a class.

Strengths:
- Objects can be cloned without coupling the code to their concrete classes.
- Repeated initialization code disappears in favor of copying pre-built
  prototypes.
- Complex objects are produced more conveniently, and configuration presets
  become an alternative to subclassing.

Costs:
- Cloning objects that contain circular references is genuinely difficult,
  and the distinction between deep and shallow copies invites aliasing bugs.

Example: Runnable implementations are available in TypeScript at
[src/Prototype](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Prototype) and in Python at
[src/Prototype](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Prototype).

### [Singleton](https://refactoring.guru/design-patterns/singleton)
Exactly one instance of a class exists, and it is globally reachable.

Strengths:
- The class is guaranteed to have only a single instance.
- The program gains one global access point to that instance.
- Initialization is lazy and occurs on the first request.

Costs:
- The pattern solves two problems at once and therefore violates the single
  responsibility principle.
- It can conceal poor architecture by allowing components to become overly
  interdependent.
- Creation requires special treatment in multithreaded environments so that
  two threads cannot construct separate instances.
- Client code becomes difficult to test, because the private constructor
  blocks the inheritance-based mocking that most test frameworks rely on.
- Here: a module-level instance or a FastAPI `Depends` provider serves the
  same purpose in this project without these costs.

Example: Runnable implementations are available in TypeScript at
[src/Singleton](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Singleton) and in Python at
[src/Singleton](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Singleton).

## Structural Patterns

### [Adapter](https://refactoring.guru/design-patterns/adapter)
A wrapper translates one interface into the interface a client expects.

Strengths:
- Interface conversion code is separated from the primary business logic,
  which satisfies the single responsibility principle.
- New adapter types can be introduced without breaking existing client code,
  which satisfies the open/closed principle.

Costs:
- The extra interfaces and classes raise overall complexity, and when you
  control the service class, changing it directly is sometimes the simpler
  and more honest fix.

Example: Runnable implementations are available in TypeScript at
[src/Adapter](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Adapter) and in Python at
[src/Adapter](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Adapter).

### [Bridge](https://refactoring.guru/design-patterns/bridge)
An abstraction and its implementation live in separate hierarchies that can
vary independently.

Strengths:
- Platform-independent classes and applications become possible.
- Client code works with high-level abstractions and is never exposed to
  platform detail.
- Abstractions and implementations can evolve independently of each other,
  which satisfies the open/closed principle.
- High-level logic and platform detail each receive a focused home, which
  satisfies the single responsibility principle.

Costs:
- Applying the pattern to a class that is already highly cohesive
  complicates the code without returning any benefit, and premature use
  amounts to pure indirection.

Example: Runnable implementations are available in TypeScript at
[src/Bridge](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Bridge) and in Python at
[src/Bridge](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Bridge).

### [Composite](https://refactoring.guru/design-patterns/composite)
Individual objects and groups of objects share one interface, so they form
a tree that the client treats uniformly.

Strengths:
- Complex tree structures become convenient to work with, because recursion
  and polymorphism carry the traversal.
- New element types can join the tree without breaking the code that
  already traverses it, in line with the open/closed principle.

Costs:
- When the participating classes differ substantially, the shared interface
  must be made so general that it loses meaning and clarity.

Example: Runnable implementations are available in TypeScript at
[src/Composite](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Composite) and in Python at
[src/Composite](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Composite).

### [Decorator](https://refactoring.guru/design-patterns/decorator)
Behavior is layered onto an object by wrapping it in other objects that
share its interface.

Strengths:
- An object's behavior can be extended without creating a new subclass.
- Responsibilities can be attached to and detached from an object at
  runtime.
- Several behaviors can be combined by stacking multiple wrappers.
- A monolithic class can be divided into focused layers, which satisfies
  the single responsibility principle.

Costs:
- Removing one specific wrapper from the middle of a stack is difficult.
- Behavior that must not depend on the order of the wrappers is hard to
  guarantee.
- The code that assembles the layers tends to look convoluted.
- Here: Python's decorator syntax and ordinary higher-order functions
  usually cover the need in this stack.

Example: Runnable implementations are available in TypeScript at
[src/Decorator](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Decorator) and in Python at
[src/Decorator](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Decorator).

### [Facade](https://refactoring.guru/design-patterns/facade)
One simple entry point stands in front of a complex subsystem.

Strengths:
- Client code is insulated from the complexity and the churn of the
  subsystem behind the facade.

Costs:
- The facade can drift into a god object that is coupled to every class in
  the application.
- Here: the per-feature `service.py` is this pattern applied deliberately,
  and the feature boundary acts as its containment.

Example: Runnable implementations are available in TypeScript at
[src/Facade](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Facade) and in Python at
[src/Facade](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Facade).

### [Flyweight](https://refactoring.guru/design-patterns/flyweight)
Shared immutable state is factored out so that huge numbers of similar
objects stay cheap.

Strengths:
- The program can save substantial memory when it genuinely holds masses of
  similar objects.

Costs:
- The pattern trades memory for processor time whenever context data must
  be recomputed on each call.
- The separation of state is opaque enough that new team members will keep
  asking why it exists.
- Here: the pattern is irrelevant in this project until profiling proves
  the need.

Example: Runnable implementations are available in TypeScript at
[src/Flyweight](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Flyweight) and in Python at
[src/Flyweight](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Flyweight).

### [Proxy](https://refactoring.guru/design-patterns/proxy)
A stand-in object controls access to the real object, for purposes such as
lazy loading, caching, or access control.

Strengths:
- The service object can be controlled without its clients knowing.
- The proxy can manage the service object's lifecycle when clients do not
  care about it.
- The proxy keeps working even when the service object is not ready or is
  unavailable.
- New proxies can be introduced without changing the service or its
  clients, in line with the open/closed principle.

Costs:
- Yet another cohort of classes complicates the code.
- Responses can arrive late because of the intermediation, and that latency
  hides behind an innocent-looking call.

Example: Runnable implementations are available in TypeScript at
[src/Proxy](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Proxy) and in Python at
[src/Proxy](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Proxy).

## Behavioral Patterns

### [Chain of Responsibility](https://refactoring.guru/design-patterns/chain-of-responsibility)
A request travels along a chain of handlers until one of them takes it.

Strengths:
- The order in which handlers examine a request is controllable.
- The classes that invoke operations are decoupled from the classes that
  perform them, which satisfies the single responsibility principle.
- New handlers can join the chain without breaking existing client code,
  which satisfies the open/closed principle.

Costs:
- A request can travel the entire chain and fall off the end unhandled, and
  nothing forces anyone to notice.

Example: Runnable implementations are available in TypeScript at
[src/ChainOfResponsibility](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/ChainOfResponsibility) and in Python at
[src/ChainOfResponsibility](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/ChainOfResponsibility).

### [Command](https://refactoring.guru/design-patterns/command)
An action is reified as an object that carries everything needed to perform
it.

Strengths:
- The classes that invoke operations are decoupled from the classes that
  perform them, which satisfies the single responsibility principle.
- New commands can be introduced without breaking existing client code,
  which satisfies the open/closed principle.
- Undo and redo become implementable, execution can be deferred or queued,
  and simple commands can be composed into larger ones.

Costs:
- A whole new layer of classes lands between senders and receivers.
- Here: a first-class function carrying its payload usually suffices in
  this stack.

Example: Runnable implementations are available in TypeScript at
[src/Command](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Command) and in Python at
[src/Command](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Command).

### [Iterator](https://refactoring.guru/design-patterns/iterator)
A collection is traversed sequentially without exposing its internal
structure.

Strengths:
- Bulky traversal logic moves out of client code and collections into
  dedicated classes, which satisfies the single responsibility principle.
- New collection and iterator types plug into existing code without
  breaking it, which satisfies the open/closed principle.
- Several iterations over one collection can run concurrently, because each
  iterator carries its own traversal state, and an iteration can pause and
  resume for the same reason.

Costs:
- The pattern is unnecessary overhead for an application that only ever
  works with simple collections.
- Direct element access can outperform iteration in some specialized
  collection types.
- Here: generators and `for await` are the built-in form in this stack, so
  a hand-written iterator class is almost never warranted.

Example: Runnable implementations are available in TypeScript at
[src/Iterator](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Iterator) and in Python at
[src/Iterator](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Iterator).

### [Mediator](https://refactoring.guru/design-patterns/mediator)
Components communicate only through a central coordinator and never
directly with each other.

Strengths:
- The web of communication collapses into a single comprehensible place,
  which satisfies the single responsibility principle.
- New mediators can be introduced without changing the components, which
  satisfies the open/closed principle.
- Coupling between components drops, and the components become portable to
  other applications.

Costs:
- Over time the mediator tends to accrete responsibility until it becomes
  exactly the god object it was introduced to prevent.

Example: Runnable implementations are available in TypeScript at
[src/Mediator](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Mediator) and in Python at
[src/Mediator](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Mediator).

### [Memento](https://refactoring.guru/design-patterns/memento)
An object's state is captured in an opaque snapshot that can be restored
later.

Strengths:
- Snapshots of the object's state can be produced without violating its
  encapsulation.
- The originator stays simple, because a caretaker maintains the history.

Costs:
- Frequent snapshots consume serious amounts of memory.
- Caretakers must track the originator's lifecycle in order to destroy
  obsolete mementos.
- Dynamic languages, including Python and JavaScript, cannot guarantee that
  the state inside a memento stays untouched.

Example: Runnable implementations are available in TypeScript at
[src/Memento](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Memento) and in Python at
[src/Memento](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Memento).

### [Observer](https://refactoring.guru/design-patterns/observer)
Subscribers register for notifications, and they receive them whenever the
observed state changes.

Strengths:
- New subscriber classes can be introduced without changing the publisher's
  code, and the reverse holds when a publisher interface exists, which
  satisfies the open/closed principle.
- Relations between objects can be established dynamically at runtime.

Costs:
- Subscribers are notified in an unpredictable order rather than in a
  guaranteed sequence.
- Listeners that are never removed leak, which this project's resource-leak
  rule already forbids.

Example: Runnable implementations are available in TypeScript at
[src/Observer](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Observer) and in Python at
[src/Observer](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Observer).

### [State](https://refactoring.guru/design-patterns/state)
An object delegates its behavior to a current-state object, and it swaps
that object on transitions.

Strengths:
- The code that belongs to each particular state is organized into its own
  class, which satisfies the single responsibility principle.
- New states can be introduced without changing the existing state classes
  or the context, which satisfies the open/closed principle.
- The context sheds its bulky state-dependent conditionals.

Costs:
- The machinery is excessive for a machine that has only a few states or
  rare transitions.
- Here: an enum combined with a lookup table often does the job in this
  stack.

Example: Runnable implementations are available in TypeScript at
[src/State](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/State) and in Python at
[src/State](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/State).

### [Strategy](https://refactoring.guru/design-patterns/strategy)
Interchangeable algorithms stand behind one interface, and the caller
chooses among them at runtime.

Strengths:
- The algorithms used inside an object can be swapped at runtime.
- The implementation details of an algorithm are isolated from the code
  that uses it.
- Composition replaces inheritance, and new strategies arrive without
  changing the context, which satisfies the open/closed principle.

Costs:
- When an application has only a few algorithms that rarely change, the
  extra classes and interfaces are dead weight.
- Clients must understand the differences between the strategies in order
  to select the proper one.
- Languages with first-class functions achieve the same variation with
  plain functions and less boilerplate, and that lighter form is the
  default in this stack.

Example: Runnable implementations are available in TypeScript at
[src/Strategy](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Strategy) and in Python at
[src/Strategy](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Strategy).

### [Template Method](https://refactoring.guru/design-patterns/template-method)
A base class fixes the skeleton of an algorithm, and subclasses fill in the
individual steps.

Strengths:
- Clients override only the steps they need, so they remain insulated from
  changes to the rest of the algorithm.
- Duplicated code is pulled up into the superclass.

Costs:
- The fixed skeleton can constrain what clients are able to express.
- Suppressing a default step in a subclass risks violating the Liskov
  substitution principle.
- Maintenance grows harder as the number of steps increases.
- Here: a function that accepts callbacks is usually the lighter form in
  this stack.

Example: Runnable implementations are available in TypeScript at
[src/TemplateMethod](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/TemplateMethod) and in Python at
[src/TemplateMethod](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/TemplateMethod).

### [Visitor](https://refactoring.guru/design-patterns/visitor)
New operations over an object structure are added without changing its
classes, by means of double dispatch.

Strengths:
- New behavior can be introduced across objects of different classes
  without modifying those classes, which satisfies the open/closed
  principle.
- Every variant of one behavior gathers in a single class, which satisfies
  the single responsibility principle.
- A visitor can accumulate useful information while it traverses a complex
  structure such as a tree.

Costs:
- Every visitor must be updated whenever an element class joins or leaves
  the hierarchy.
- Visitors may lack the necessary access to the private state of the
  elements they are supposed to work with.

Example: Runnable implementations are available in TypeScript at
[src/Visitor](https://github.com/RefactoringGuru/design-patterns-typescript/tree/main/src/Visitor) and in Python at
[src/Visitor](https://github.com/RefactoringGuru/design-patterns-python/tree/main/src/Visitor).
