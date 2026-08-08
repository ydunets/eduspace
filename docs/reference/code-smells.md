# Code Smells Reference

This document covers code smells as catalogued by refactoring.guru, and it
is the companion to [refactoring-techniques.md](refactoring-techniques.md),
because each smell's treatment names techniques that are defined there. The smells index
and the five Bloater pages were fetched on 2026-08-08; the entries
paraphrase each page's Signs, Reasons, Treatment, and Payoff sections in
original wording, and project-specific guidance is marked "Here:". The full
treatments are at https://refactoring.guru/refactoring/smells

## Taxonomy

| Group | Smells |
| --- | --- |
| [Bloaters](https://refactoring.guru/refactoring/smells/bloaters) (detailed below) | Long Method, Large Class, Primitive Obsession, Long Parameter List, Data Clumps |
| [Object-Orientation Abusers](https://refactoring.guru/refactoring/smells/oo-abusers) | Alternative Classes with Different Interfaces, Refused Bequest, Switch Statements, Temporary Field |
| [Change Preventers](https://refactoring.guru/refactoring/smells/change-preventers) | Divergent Change, Parallel Inheritance Hierarchies, Shotgun Surgery |
| [Dispensables](https://refactoring.guru/refactoring/smells/dispensables) | Comments, Duplicate Code, Data Class, Dead Code, Lazy Class, Speculative Generality |
| [Couplers](https://refactoring.guru/refactoring/smells/couplers) | Feature Envy, Inappropriate Intimacy, Incomplete Library Class, Message Chains, Middle Man |

The remaining four groups can be detailed in this document in the same way,
from their individual pages, whenever the need arises.

## Bloaters

Bloaters are code elements that have grown so large that they are hard to
work with. They accumulate gradually, and no single commit creates one.

### [Long Method](https://refactoring.guru/smells/long-method)

- **Signs.** A method has grown long enough to require internal navigation,
  and anything beyond roughly ten lines already deserves scrutiny.
- **Why it appears.** Code is continuously added to existing methods and is
  rarely removed, because extending a method is always easier than starting
  a new one, and each addition of "just two more lines" compounds into
  tangle.
- **Treatment.** Extract Method applies wherever a fragment needs an
  explanatory comment. When local variables block the extraction, Replace
  Temp with Query, Introduce Parameter Object, or Preserve Whole Object
  clears the way first. Decompose Conditional handles the branching, and
  Replace Method with Method Object remains the last resort.
- **Payoff.** Short methods are the ones that survive: they are easier to
  read and maintain, and they eliminate the hiding places where duplicate
  code accumulates. The argument about method-call overhead is negligible in
  practice.
- **Here:** The thin-router rule and the TDD refactor step are the standing
  defenses in this project, and a router or service function that needs a
  section comment is asking for Extract Method.

### [Large Class](https://refactoring.guru/smells/large-class)

- **Signs.** A class or module contains too many fields, methods, or lines
  to hold in mind at once.
- **Why it appears.** Classes start small and bloat as the program grows,
  because dropping a new feature into an existing class is the path of least
  resistance.
- **Treatment.** Extract Class separates a coherent secondary
  responsibility. Extract Subclass handles behavior that is variant or
  rarely used. Extract Interface names the operations that a client set
  actually needs. Duplicate Observed Data applies to GUI classes that hold
  domain data.
- **Payoff.** Developers no longer need to remember an entire attribute
  inventory in order to make one change, and splitting a large class
  typically surfaces and removes duplication.
- **Here:** The feature-package structure is the containment in this
  project; a `service.py` that accumulates a second concern splits by
  Extract Class into a sibling module inside the same feature, not into a
  shared utilities dump.

### [Primitive Obsession](https://refactoring.guru/smells/primitive-obsession)

- **Signs.** Primitives stand in for domain concepts such as money, phone
  numbers, or ranges; constants encode information; string constants serve
  as field names.
- **Why it appears.** Creating a primitive field is momentarily easier than
  creating a type, and each such quick fix invites the next until the class
  becomes unwieldy.
- **Treatment.** Replace Data Value with Object groups related primitives.
  Introduce Parameter Object or Preserve Whole Object applies when the
  primitives travel through signatures. Replace Type Code with Class, with
  Subclasses, or with State/Strategy handles coded values, and Replace Array
  with Object handles positional arrays of mixed meaning.
- **Payoff.** The code gains flexibility because behavior gets a home, it
  gains understandability because operations gather beside their data, and
  duplication becomes visible.
- **Here:** The idiomatic forms are Pydantic types and `Enum` on the
  backend, with branded types and union literals on the frontend, and
  absolute rule five, which forbids magic numbers and strings, is the first
  line of defense.

### [Long Parameter List](https://refactoring.guru/smells/long-parameter-list)

- **Signs.** A function takes more than three or four parameters, and its
  call sites become hard to read and to write correctly.
- **Why it appears.** Several algorithms have been merged into one method,
  or an attempt to avoid dependencies passes data in piecemeal instead of
  letting the method reach it.
- **Treatment.** Replace Parameter with Method Call applies when an argument
  is merely the result of a call the method could make itself. Preserve
  Whole Object passes the object instead of plucking its fields. Introduce
  Parameter Object consolidates arguments that come from different sources
  but form one concept.
- **Payoff.** Signatures become shorter and more readable, and the
  consolidation often exposes duplicate code that was invisible before.
- **Caveat.** A parameter must not be removed if its removal would create an
  unwanted dependency between classes; the site flags this explicitly.
- **Here:** Endpoints in this project already take one Pydantic schema by
  design, so this smell mostly threatens service-layer functions; three or
  more shared scalars there, such as pagination values, become a schema.

### [Data Clumps](https://refactoring.guru/smells/data-clumps)

- **Signs.** The same group of variables recurs across signatures and
  classes, and connection parameters are the classic case. The test is
  simple: delete one value, and if the rest stop making sense, the group is
  one concept.
- **Why it appears.** Poor structure and copy-paste programming replicate
  the group instead of naming it.
- **Treatment.** Extract Class applies when the clump lives as repeated
  fields. Introduce Parameter Object applies when it travels through
  parameters. Preserve Whole Object applies when an existing object already
  carries the values. The operations on that data then move into the new
  class.
- **Payoff.** Operations on the data gather in one place instead of being
  scattered through the code, and the overall code size drops.
- **Here:** A clump that crosses the API boundary becomes a shared Pydantic
  schema mirrored by a TypeScript type in the client seam, so both sides
  name the concept exactly once.
