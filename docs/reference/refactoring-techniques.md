# Refactoring Techniques Reference

This document covers the 66 classic refactoring techniques as catalogued by
refactoring.guru, which derives from Fowler's *Refactoring*, grouped as on
the site. The catalog page grounds the list and the grouping; the Composing
Methods group and its nine technique pages were additionally fetched on
2026-08-08, so those entries carry the site's Problem, Solution, Benefits,
and Drawbacks substance in detail. The remaining groups are paraphrased from
the standard literature, and their per-technique pages can be folded in the
same way when needed. All wording is original. The full treatments are at
https://refactoring.guru/refactoring/catalog

This document is the companion to [code-smells.md](code-smells.md), which
diagnoses the problems that the techniques below remedy, so the two are best
read together: the smell identifies what is wrong, and the technique names
the move that corrects it.

**Project guardrails.** Refactoring is the third step of this repository's
TDD loop, and it is always behavior-preserving: the tests stay green before
and after. Several techniques are already mandated as absolute rules, since
Replace Magic Number with Symbolic Constant is rule five and Replace Nested
Conditional with Guard Clauses is the "keep branching flat" rule. Many
entries assume Java-era class ceremony; in Python and TypeScript,
properties, dataclasses, first-class functions, and union types often
achieve the same goal with less machinery. Many techniques also come in
inverse pairs, such as Extract and Inline, Pull Up and Push Down, or Hide
Delegate and Remove Middle Man; neither direction is inherently better,
because the code smell decides.

## Composing Methods

This group is detailed from the individual technique pages. Each entry
states the problem the technique addresses, the move itself, what the move
pays off, and what deserves caution.

### [Extract Method](https://refactoring.guru/extract-method)
- Problem: A fragment inside a larger function forms a coherent group of
  its own.
- Move: The fragment is relocated into a new function whose name states its
  intent, and the original site calls that function.
- Pays off: Descriptive names make the host function read as documentation;
  the extracted function becomes reusable, which cuts duplication; isolating
  the code reduces errors caused by stray variable modification.
- Watch out: Local variables must be threaded through as parameters or
  return values, which is where the mechanical care goes; over-extraction
  scatters the logic into one-line indirection hops.
- Here: This is the first tool against the Long Method smell, and a fragment
  that needs an explanatory comment is the extraction signal.

### [Inline Method](https://refactoring.guru/inline-method)
- Problem: A method's body is more obvious than its name, which often
  happens after evolution has hollowed the method into pure delegation.
- Move: Every call is replaced with the method's body, and the method is
  then deleted.
- Pays off: The technique dissolves the confusing tangle that accumulating
  delegation-only methods create, and the codebase becomes more direct.
- Watch out: A method that subclasses override must never be inlined,
  because inlining destroys the polymorphic seam; methods whose names
  genuinely clarify should be kept, and many call sites deserve a second
  thought.

### [Extract Variable](https://refactoring.guru/extract-variable)
- Problem: An expression is too dense to understand at a glance.
- Move: The meaningful parts of the expression are assigned to variables
  whose names explain their purpose.
- Pays off: Dense conditionals and formulas become self-documenting; a
  well-named variable replaces a comment; the technique is often the
  stepping stone to Extract Method when the expression recurs elsewhere.
- Watch out: The line count grows; extracting the arms of a condition such
  as `a() or b()` forfeits short-circuit evaluation, so both sides always
  run, which matters when the calls are expensive or side-effecting.

### [Inline Temp](https://refactoring.guru/inline-temp)
- Problem: A temporary variable merely aliases a simple expression and
  serves no other purpose.
- Move: The expression is substituted at each reference, and the variable
  is deleted.
- Pays off: The technique has little standalone value; its real role is to
  clear the ground for Replace Temp with Query and Extract Method.
- Watch out: A seemingly redundant temp may be caching an expensive call
  that is used several times, and inlining it would re-execute the call each
  time, so the caching role must be checked first.

### [Replace Temp with Query](https://refactoring.guru/replace-temp-with-query)
- Problem: The result of an expression is parked in a local variable for
  later use.
- Move: The expression is extracted into a function, and that function is
  called wherever the local was read.
- Pays off: A name such as `tax_total()` communicates more than the raw
  calculation does; when the same expression hides in other methods, the
  shared function removes the duplication.
- Watch out: The overhead of a function call compared to a variable read is
  real but usually negligible; the technique should be skipped when the temp
  is a genuine cache of a costly computation.

### [Split Temporary Variable](https://refactoring.guru/split-temporary-variable)
- Problem: One local variable is reused to store several unrelated
  intermediate values.
- Move: Each value receives its own descriptively named variable.
- Pays off: Each variable carries one responsibility, so a change to one
  use cannot corrupt another; readability improves over generic names such
  as `temp`; the technique prepares later extraction.
- Watch out: This move is the deliberate inverse of Inline Temp, so the
  smell decides the direction; loop accumulators legitimately reuse a
  single variable.

### [Remove Assignments to Parameters](https://refactoring.guru/remove-assignments-to-parameters)
- Problem: A parameter is reassigned in the middle of the method body,
  which blurs what the parameter holds at any given point.
- Move: The parameter is copied into a local variable at the top of the
  method, and all subsequent work uses the local.
- Pays off: The technique prevents by-reference side effects from escaping
  to the caller; the parameter keeps meaning its input, which matches what
  the signature promises; repeated code becomes easier to extract.
- Watch out: The cost is one extra local variable, which is negligible
  against the clarity gained.

### [Replace Method with Method Object](https://refactoring.guru/replace-method-with-method-object)
- Problem: A method is so long, and its local variables are so intertwined,
  that Extract Method cannot get a grip.
- Move: The method is promoted to its own class, the locals become fields
  of that class, and the method is then decomposed freely inside it.
- Pays off: The technique unlocks decomposition that was mechanically
  impossible, and the helper methods live in the new class instead of
  polluting the original one.
- Watch out: An entire extra class is real complexity, and it is justified
  only by the maintainability it buys.
- Here: A closure or a cluster of module-level functions usually achieves
  the same result in Python and TypeScript before a class is warranted.

### [Substitute Algorithm](https://refactoring.guru/substitute-algorithm)
- Problem: An algorithm should be replaced wholesale rather than patched
  incrementally.
- Move: The method body is rewritten around the new algorithm.
- Pays off: A clean rewrite beats gradual fixing when a simpler or faster
  approach exists; a library implementation can replace custom code together
  with its maintenance burden; when requirements shift far enough, this
  technique is the exit from an unsalvageable algorithm.
- Watch out: The existing method should first be simplified with Extract
  Method so that the swap stays small, and the old and new implementations
  must be verified to produce matching results before the change is
  committed.
- Here: The TDD suite is exactly that verification harness.

## Moving Features between Objects

### [Move Method](https://refactoring.guru/move-method)
Move Method relocates a function to the class or module whose data it
primarily uses. It pays off by placing behavior beside its data and by
cutting cross-feature coupling, which the feature-package rule depends on.
Its cost is churn across call sites, so the move should follow a clear pull
rather than speculation.

### [Move Field](https://refactoring.guru/move-field)
Move Field relocates a field to the class that actually uses it. It pays
off by letting data live beside its behavior. In this project a
schema-adjacent move implies an Alembic migration, which is its real cost.

### [Extract Class](https://refactoring.guru/extract-class)
Extract Class splits one class that performs two jobs into two classes. It
pays off by restoring single responsibility and by shrinking god objects.
Premature splitting multiplies tiny classes and plumbing, which is the cost
to weigh.

### [Inline Class](https://refactoring.guru/inline-class)
Inline Class folds a class that no longer earns its keep into its user. It
pays off by removing empty abstraction after the responsibilities have
drained away. It carries no real cost when the class is truly vestigial.

### [Hide Delegate](https://refactoring.guru/hide-delegate)
Hide Delegate adds a method so that callers stop reaching through an object
to its delegate. It pays off because callers no longer break when the
delegation chain changes. Too much hiding turns the host into a forwarding
middle man, which is the opposing smell.

### [Remove Middle Man](https://refactoring.guru/remove-middle-man)
Remove Middle Man lets callers talk to the delegate directly when a class
only forwards calls. It pays off by deleting boilerplate delegation. It
re-exposes the structure that Hide Delegate concealed, so the dominant
smell decides the direction.

### [Introduce Foreign Method](https://refactoring.guru/introduce-foreign-method)
Introduce Foreign Method adds a helper in your own code for an operation
that a library class lacks. It pays off by keeping the workaround visible
and local. It also signals that the gap should eventually be fixed in the
proper place.

### [Introduce Local Extension](https://refactoring.guru/introduce-local-extension)
Introduce Local Extension wraps or subclasses a library class in order to
add several missing behaviors at once. It pays off by gathering scattered
foreign methods in one place. The wrapper can drift as the library evolves,
and in this project plain functions are usually preferable.

## Organizing Data

### [Change Value to Reference](https://refactoring.guru/change-value-to-reference)
Change Value to Reference replaces many equal copies with one shared
object. It pays off by giving updates a single instance when identity
matters. It introduces shared mutable state, and in this stack the database
row already serves as the reference.

### [Change Reference to Value](https://refactoring.guru/change-reference-to-value)
Change Reference to Value replaces a shared object with immutable copies.
It pays off because immutability simplifies reasoning and concurrency. It
is the wrong move when true identity and in-place updates matter.

### [Duplicate Observed Data](https://refactoring.guru/duplicate-observed-data)
Duplicate Observed Data mirrors domain data into a presentation layer that
observation keeps in sync. It pays off by separating GUI state from domain
state. In this project it is largely superseded, because TanStack Query is
the synchronized mirror.

### [Self Encapsulate Field](https://refactoring.guru/self-encapsulate-field)
Self Encapsulate Field makes a class access its own field through
accessors. It pays off by creating a seam for lazy computation or
validation. Python properties and TypeScript getters make the move nearly
free, and equally often unnecessary.

### [Replace Data Value with Object](https://refactoring.guru/replace-data-value-with-object)
Replace Data Value with Object promotes a primitive, such as a phone number
string, into a small typed object. It pays off by giving behavior and
validation a home and by fighting primitive obsession. The object ceremony
is its cost, and a Pydantic type or a branded TypeScript type is the local
idiom.

### [Replace Array with Object](https://refactoring.guru/replace-array-with-object)
Replace Array with Object replaces a positional array of mixed meaning with
an object that has named fields. It pays off by eliminating index-based
access bugs. It carries no real cost, because dataclasses and interfaces
are the direct idiom in this stack.

### [Change Unidirectional Association to Bidirectional](https://refactoring.guru/change-unidirectional-association-to-bidirectional)
This technique adds a back-reference so that both objects know about each
other. It pays off with convenient navigation in both directions. It costs
coupling and a synchronization burden, and SQLAlchemy's `back_populates`
manages that burden when the link is genuinely needed.

### [Change Bidirectional Association to Unidirectional](https://refactoring.guru/change-bidirectional-association-to-unidirectional)
This technique drops the direction of a two-way link that is not needed. It
pays off with less coupling and no synchronization invariant. Some
traversals become queries, which is usually the right trade.

### [Encapsulate Field](https://refactoring.guru/encapsulate-field)
Encapsulate Field makes a public field private behind accessors. It pays
off with controlled mutation. It is Java-era ceremony in this stack, so
Python properties or TypeScript readonly fields should be used where
control is actually required.

### [Encapsulate Collection](https://refactoring.guru/encapsulate-collection)
Encapsulate Collection exposes a read-only view plus add and remove
methods instead of the raw mutable collection. It pays off because
invariants survive and callers cannot mutate state behind the owner's
back. The API surface grows slightly, and the move is worthwhile on domain
aggregates.

### [Replace Magic Number with Symbolic Constant](https://refactoring.guru/replace-magic-number-with-symbolic-constant)
This technique names a bare literal. It pays off with intent and a single
point of change, and it is absolute rule five in this repository. It
carries no cost.

### [Replace Type Code with Class](https://refactoring.guru/replace-type-code-with-class)
Replace Type Code with Class wraps a raw type-flag value in its own type.
It pays off with type safety over stringly-typed flags. In this stack an
`Enum` in Python or a union literal in TypeScript is the lighter, standard
form.

### [Replace Type Code with Subclasses](https://refactoring.guru/replace-type-code-with-subclasses)
This technique gives each type-code value its own subclass with
specialized behavior. It pays off by letting behavior vary by type without
conditionals. It locks the design into inheritance, so it applies only when
behavior truly diverges per value.

### [Replace Type Code with State/Strategy](https://refactoring.guru/replace-type-code-with-state-strategy)
This technique delegates type-dependent behavior to a swappable state
object. It pays off where the type code changes at runtime, which
subclassing cannot accommodate. It brings pattern machinery, and a function
table often suffices in this stack.

### [Replace Subclass with Fields](https://refactoring.guru/replace-subclass-with-fields)
Replace Subclass with Fields collapses subclasses that differ only in
constant data into fields on the parent. It pays off by deleting a needless
hierarchy. It carries no cost when behavior does not actually differ.

## Simplifying Conditional Expressions

### [Consolidate Conditional Expression](https://refactoring.guru/consolidate-conditional-expression)
This technique merges several conditions that share one result into a
single named check. It pays off by replacing a pile of conditions with one
intent-revealing predicate. It carries no cost as long as the extracted
name is honest.

### [Consolidate Duplicate Conditional Fragments](https://refactoring.guru/consolidate-duplicate-conditional-fragments)
This technique hoists code that is repeated in every branch out of the
conditional. It pays off by removing duplication and shrinking the
branches. It carries no cost.

### [Decompose Conditional](https://refactoring.guru/decompose-conditional)
Decompose Conditional extracts the condition, the then-branch, and the
else-branch into named functions. It pays off because complex branching
then reads as prose. Over-decomposing a simple if statement adds noise, so
the size of the conditional decides.

### [Replace Conditional with Polymorphism](https://refactoring.guru/replace-conditional-with-polymorphism)
This technique moves per-type branches into overriding methods on the type
hierarchy. It pays off by eliminating a switch on type that recurs across
the codebase. It only pays when the same dispatch recurs, because a single
switch is fine as it is.

### [Remove Control Flag](https://refactoring.guru/remove-control-flag)
Remove Control Flag replaces a boolean flag that steers a loop with break,
continue, or return. It pays off with direct control flow. It carries no
cost in modern code.

### [Replace Nested Conditional with Guard Clauses](https://refactoring.guru/replace-nested-conditional-with-guard-clauses)
This technique flattens nesting by returning early for edge cases. It pays
off because the happy path then reads from top to bottom, and it is already
a standing rule in this project. It carries no cost.

### [Introduce Null Object](https://refactoring.guru/introduce-null-object)
Introduce Null Object replaces null checks with an object that exhibits
neutral default behavior. It pays off by deleting scattered guards. Silent
defaults can hide real absence, and this project's rules prefer explicit
optional types at boundaries, so the technique should be used sparingly.

### [Introduce Assertion](https://refactoring.guru/introduce-assertion)
Introduce Assertion makes an assumed invariant explicit with an assertion.
It pays off by turning silent assumptions into loud failures near the
cause. Assertions are not error handling, so boundaries still validate
their input.

## Simplifying Method Calls

### [Add Parameter](https://refactoring.guru/add-parameter)
Add Parameter passes additional data that a method now needs. It is the
simplest correct move when the caller already has the data. Long parameter
lists are its cost, so a parameter object deserves consideration at three
or more parameters.

### [Remove Parameter](https://refactoring.guru/remove-parameter)
Remove Parameter deletes a parameter that is no longer used. It pays off
because honest signatures stop misleading readers. It carries no cost,
since the type checker finds every call site.

### [Rename Method](https://refactoring.guru/rename-method)
Rename Method renames a function whose name no longer says what it does. It
is the cheapest and highest-value refactoring there is. With tooling it
carries no cost beyond churn in the diff.

### [Separate Query from Modifier](https://refactoring.guru/separate-query-from-modifier)
This technique splits a function that both returns a value and mutates
state. It pays off because queries become safe to call anywhere and
mutations become explicit. Two calls replace one, and that trade is almost
always worth it.

### [Parameterize Method](https://refactoring.guru/parameterize-method)
Parameterize Method merges near-identical functions that differ only in an
embedded value. It pays off with one function and one place to fix. A
boolean parameter that forks the entire body is a sign that the functions
should stay split.

### [Introduce Parameter Object](https://refactoring.guru/introduce-parameter-object)
This technique bundles parameters that always travel together into one
object. It pays off by naming a concept and by shortening signatures
consistently. A Pydantic model or a TypeScript interface makes the move
cheap, and unrelated arguments should not be bundled merely to shorten a
list.

### [Preserve Whole Object](https://refactoring.guru/preserve-whole-object)
Preserve Whole Object passes the object itself instead of plucking several
fields from it. It pays off with signatures that stay stable as the needed
fields change. It widens coupling to the whole object, so it is wrong
across feature boundaries where a narrow schema is the contract.

### [Remove Setting Method](https://refactoring.guru/remove-setting-method)
Remove Setting Method deletes setters for fields that should be immutable
after construction. It pays off by enforcing the intended immutability.
Frozen dataclasses and readonly fields are the idiom, so it carries no
cost.

### [Replace Parameter with Explicit Methods](https://refactoring.guru/replace-parameter-with-explicit-methods)
This technique splits a method that switches on a mode parameter into one
method per mode. It pays off because each entry point becomes simple and
typed. The API surface grows, and the move is wrong when the modes are
open-ended data.

### [Replace Parameter with Method Call](https://refactoring.guru/replace-parameter-with-method-call)
This technique lets the method compute a value itself instead of receiving
it. It pays off with simpler call sites when the callee can cheaply
self-serve. It hides a dependency, and it is wrong when callers
legitimately vary the value.

### [Hide Method](https://refactoring.guru/hide-method)
Hide Method makes a method private when no external caller remains. It
pays off by shrinking the public surface, and the underscore convention
expresses it in Python. It carries no cost.

### [Replace Constructor with Factory Method](https://refactoring.guru/replace-constructor-with-factory-method)
This technique creates objects through a named function rather than a raw
constructor. It pays off when creation needs naming, caching, or the
ability to return subtypes. It adds indirection, so it is unnecessary until
construction logic actually varies.

### [Replace Error Code with Exception](https://refactoring.guru/replace-error-code-with-exception)
This technique raises an exception instead of returning a sentinel code.
It pays off because errors can no longer be silently ignored, and it is
the Python idiom throughout. On the Effect side of this project, the typed
error channel is the equivalent, and untyped throwing is the thing being
replaced.

### [Replace Exception with Test](https://refactoring.guru/replace-exception-with-test)
This technique checks a predictable condition instead of catching the
exception that the condition causes. It pays off because control flow
stops abusing exceptions for expected cases. Race conditions between the
check and the use are the hazard to watch.

## Dealing with Generalization

### [Pull Up Field](https://refactoring.guru/pull-up-field)
Pull Up Field moves a field that is duplicated in sibling classes into the
superclass. It pays off by removing duplication across the hierarchy. It
applies only where a hierarchy already earns its keep.

### [Pull Up Method](https://refactoring.guru/pull-up-method)
Pull Up Method moves an identical method from sibling classes into the
superclass. It pays off with one implementation to maintain. Near-identical
is not identical, so the behavior must be unified first.

### [Pull Up Constructor Body](https://refactoring.guru/pull-up-constructor-body)
This technique moves shared construction steps into the superclass
constructor. It pays off by removing initialization duplication.
Constructor chains grow implicit ordering, which deserves attention.

### [Push Down Field](https://refactoring.guru/push-down-field)
Push Down Field moves a field that only one subclass uses down into that
subclass. It pays off because the superclass stops carrying what most
children ignore. It carries no cost, being the honest inverse of Pull Up
Field.

### [Push Down Method](https://refactoring.guru/push-down-method)
Push Down Method moves a method that only one subclass uses down into that
subclass. It pays off for the same reason as Push Down Field, and it
carries no cost.

### [Extract Subclass](https://refactoring.guru/extract-subclass)
Extract Subclass creates a subclass for behavior that only some instances
exhibit. It pays off by giving variant behavior a home. Composition or a
field flag is often lighter, because hierarchies harden over time.

### [Extract Superclass](https://refactoring.guru/extract-superclass)
Extract Superclass creates a shared parent for two classes with common
behavior. It pays off by removing duplication without touching either
public API. Shallow inheritance for code sharing alone is its risk, and a
shared module is often preferable.

### [Extract Interface](https://refactoring.guru/extract-interface)
Extract Interface names the subset of an API that several clients rely on.
It pays off because typed Protocols in Python and interfaces in TypeScript
decouple callers from concrete classes. An interface per class with a
single implementation is ceremony without benefit.

### [Collapse Hierarchy](https://refactoring.guru/collapse-hierarchy)
Collapse Hierarchy merges a superclass and a subclass that have grown
indistinguishable. It pays off by deleting a vestigial layer. It carries no
cost when the two have truly converged.

### [Form Template Method](https://refactoring.guru/form-template-method)
Form Template Method aligns similar algorithms in sibling classes and then
pulls the shared skeleton up. It pays off with a shared workflow and
localized variation. It couples through inheritance, and a function that
takes callbacks is the lighter local form.

### [Replace Inheritance with Delegation](https://refactoring.guru/replace-inheritance-with-delegation)
This technique holds the former parent as a field and forwards calls to
it. It pays off by escaping a wrong is-a relationship, in the spirit of
composition over inheritance. Forwarding boilerplate for the methods
actually used is its cost.

### [Replace Delegation with Inheritance](https://refactoring.guru/replace-delegation-with-inheritance)
This technique inherits from the delegate when forwarding already covers
the delegate's whole surface. It pays off by deleting wall-to-wall
forwarding methods. It applies only when the is-a relationship is genuinely
true.
