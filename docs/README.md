# EduSpace Documentation Index

This folder is the entry point for every document in the project. It is
linked into two Obsidian vaults, so the same files can be read either in the
editor or as notes: the project vault at `notes/notes-fullstack` reaches
them through a relative link named `docs`, and the personal vault at
`~/Documents/Notes` reaches them through a link named `eduspace-docs`. Both
links point at the same files, which means an edit made anywhere is an edit
made everywhere, and no copy is ever out of date.

## Plan

- [EduSpace Architecture](ideas/eduspace-architecture.md) records what the
  product is and whom it serves, the agreed stack, the repository layout,
  the architectural principles, the working method, the delivery slices, and
  the assumptions still to be tested. It is the document to read first,
  because every other decision refers back to it.
- [CONTEXT.md](../CONTEXT.md) is the domain glossary. It defines each term in
  one or two sentences and names the synonyms to avoid, so that the code, the
  tests and these documents all use the same word for the same thing.

## Decision Records

Each record states a decision that is hard to reverse, that a reader would
otherwise find surprising, and that was chosen over genuine alternatives.

- [0001 Authentication implemented in FastAPI](adr/0001-authentication-in-fastapi.md)
- [0002 Hand-authored CSS](adr/0002-hand-authored-css.md)
- [0003 Vendored examples excluded from version control](adr/0003-examples-excluded-from-version-control.md)

## Study References

These documents are teaching material as much as reference material, so
each one is written in complete sentences, states where its content came
from, and marks project-specific guidance with the prefix "Here:".

- [Design Patterns](reference/design-patterns.md) covers the 22 classic
  patterns with their strengths, their costs, links to each source page, and
  runnable examples in both TypeScript and Python.
- [Refactoring Techniques](reference/refactoring-techniques.md) covers the
  66 catalogued techniques, with the Composing Methods group treated in
  depth from its individual pages.
- [Code Smells](reference/code-smells.md) covers the smell taxonomy and
  treats the Bloaters group in depth, naming the techniques that remedy
  each smell.
- [React Patterns](reference/react-patterns.md) collects the patterns taught
  by the official documentation, by Steve Kinney's TypeScript labs, and by
  Brian Holt's Intermediate React course, including the concurrent hooks.
- [TanStack Query TypeScript](reference/tanstack-query-typescript.md)
  collects the typing patterns that the library's own documentation teaches,
  from inference through the query-options factories.
- [Testing Patterns](reference/testing-patterns.md) analyses the test suite
  of kentcdodds.com at a pinned commit, establishing what its author does
  rather than what he recommends, and names the seven patterns worth
  adopting here.
- [Dependency Injection](reference/dependency-injection.md) compares the
  frontend approaches with Fastify's encapsulated registry, the NestJS
  container, and the function-level injection that this project's backend
  uses.
- [JavaScript Reactivity Patterns](reference/javascript-reactivity-patterns.md)
  explains the mechanisms underneath every reactive tool in this stack, from
  publish and subscribe through proxies, observables, and signals, to the
  browser's own observers.
- [CSS Fundamentals](reference/css-fundamentals.md) follows Kevin Powell's
  course through its twelve lessons, from the box model to transforms.

## Local Examples

The folder `reference/examples` holds the official RefactoringGuru example
implementations in TypeScript and Python. It is deliberately excluded from
version control, because RefactoringGuru licenses that source under CC
BY-NC-ND 4.0, and the NonCommercial and NoDerivatives terms are incompatible
with redistribution through a public repository. Restore the folder locally
with the two commands below, which double as the update path, since each
clone keeps its own `.git` directory and therefore accepts `git pull`.

```bash
git clone https://github.com/RefactoringGuru/design-patterns-typescript docs/reference/examples/design-patterns-typescript
```

```bash
git clone https://github.com/RefactoringGuru/design-patterns-python docs/reference/examples/design-patterns-python
```

Obsidian indexes those source files as ordinary vault entries, so adding
`reference/examples` to the vault's excluded-files setting keeps the file
explorer and the search results focused on the notes.

## Conventions

Every reference document links to the exact page it draws from, states
plainly which parts were fetched and which were paraphrased from general
knowledge, and expresses each explanation as a full sentence rather than a
fragment. The coding rules that these references support live in
[CLAUDE.md](../CLAUDE.md) at the repository root and in the path-scoped
files under `.claude/rules`.
