# EduSpace Project Rules

Domain glossary: CONTEXT.md. Every term in it means one thing; use those
words and no synonyms.
Architecture and decisions: docs/ideas/eduspace-architecture.md.
Decision records: docs/adr/.
Path-scoped rules: .claude/rules/code-rules-backend.md (Python) and
.claude/rules/code-rules-frontend.md (TypeScript, e2e).
Design-pattern reference: docs/reference/design-patterns.md.
Refactoring reference: docs/reference/refactoring-techniques.md.
Code-smells reference: docs/reference/code-smells.md.
React-patterns reference: docs/reference/react-patterns.md.
Testing-patterns reference: docs/reference/testing-patterns.md.
Dependency-injection reference: docs/reference/dependency-injection.md.
JavaScript-reactivity reference: docs/reference/javascript-reactivity-patterns.md.
CSS-fundamentals reference: docs/reference/css-fundamentals.md.
TanStack Query TypeScript reference: docs/reference/tanstack-query-typescript.md.

## Absolute Coding Rules

These apply to every file in this repository, for every contributor and
agent, regardless of local configuration.

1. No partial implementation. Complete the feature or fix end to end before
   committing.
2. No code duplication. Check headers and existing functions before writing
   new ones. Use intent-clear names so shared code is easy to find.
3. No dead code. Delete completely or use; never leave it commented out or
   orphaned.
4. No cheater tests. Tests must reflect real usage and be designed to catch
   real bugs. Verbose tests double as debugging documentation.
5. No magic numbers or strings. Use named constants. Write STATUS_OK,
   NOT_FOUND, ENDPOINTS.USERS, never hardcoded 200, 404, "/api/users".
6. No inconsistent naming. Read the codebase's naming patterns and follow
   them exactly.
7. No over-engineering. Add abstractions and patterns only when they solve a
   stated problem. Prefer simple functions.
8. No mixed concerns. A function does one thing. Database logic stays
   separate from HTTP logic stays separate from validation.
9. No inconsistent APIs. Two functions doing similar work must have the same
   parameter order and return the same shape (getUser(id, options) and
   updateUser(id, options), not updateUser(options, id)).
10. No callback hell. Use async/await and break nested operations into
    separate functions.
11. No resource leaks. Close database connections, clear timeouts, remove
    event listeners, release file handles.
