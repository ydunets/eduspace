# TanStack Query TypeScript Patterns Reference

This document collects the TypeScript patterns that TanStack Query's own
documentation teaches. The TypeScript guide and the query-options guide were
fetched from the official source at
https://tanstack.com/query/latest/docs/framework/react/typescript and
https://tanstack.com/query/latest/docs/framework/react/guides/query-options
on 2026-08-08. The prose is paraphrased in original wording, the code
examples are written for this document, and project-specific guidance is
marked "Here:".

**Here:** In this project TanStack Query sits directly outside the Effect
seam: the API client's Effect programs are executed at the module edge and
returned as typed Promises, and those functions become the `queryFn` and
mutation functions described below. The patterns in this file are therefore
the contract between `src/api/` and everything that renders.

## 1. Rely on Inference, Not Annotations

TanStack Query infers the data type from the return type of `queryFn`, and
a `select` transformation narrows it further, so explicit generic
parameters on `useQuery` are almost never needed. The inferred `data` is a
union with `undefined`, because the query may not have resolved yet.

Example:
```tsx
const { data } = useQuery({
  queryKey: ["courses"],
  queryFn: fetchCourses, // returns Promise<Course[]>
});
// data is inferred as Course[] | undefined
```

Source: https://tanstack.com/query/latest/docs/framework/react/typescript

## 2. Narrow with Status Flags

The result object is a discriminated union, so checking a status flag such
as `isSuccess` narrows `data` from its `undefined`-bearing union to the
resolved type. This is ordinary TypeScript narrowing, and it replaces
non-null assertions.

Example:
```tsx
const { data, isSuccess } = useQuery(courseOptions(id));
if (isSuccess) {
  // data is Course here, not Course | undefined
  return <CourseView course={data} />;
}
```

Source: https://tanstack.com/query/latest/docs/framework/react/typescript

## 3. Type Errors by Narrowing, Not by Generics

The `error` field is typed as `Error` by default, and the documentation
recommends narrowing with a type guard at the usage site rather than
forcing a custom error type through generic parameters, because guards keep
inference intact.

Example:
```tsx
const { error } = useQuery(courseOptions(id));
if (error instanceof ApiError) {
  // error carries the typed payload of the client's tagged error
  return <ErrorPanel status={error.status} />;
}
```

Here: the client seam's `Data.TaggedError` classes (`ApiError`,
`AuthError`, `ValidationError`) are ordinary classes at runtime, so
`instanceof` narrowing works exactly as the guide describes.

Source: https://tanstack.com/query/latest/docs/framework/react/typescript

## 4. Register Global Types Once (Module Augmentation)

When every query in the application shares one error shape or one `meta`
shape, the `Register` interface can be augmented once, and inference then
carries the registered types everywhere without per-call annotations. The
same mechanism types `queryMeta`, `mutationMeta`, `queryKey`, and
`mutationKey` globally.

Example:
```ts
declare module "@tanstack/react-query" {
  interface Register {
    defaultError: ApiError | AuthError | ValidationError;
  }
}
```

Here: this augmentation belongs in a single declaration file inside
`src/api/`, since the error union is the client seam's public contract, and
it removes the need for the `instanceof` narrowing in pattern three wherever
the union itself is specific enough.

Source: https://tanstack.com/query/latest/docs/framework/react/typescript

## 5. The `queryOptions` Factory

The `queryOptions` helper bundles `queryKey`, `queryFn`, and any other
settings into one definition that returns its input unchanged at runtime
but preserves full inference at the type level. The documented practice is
a factory function per entity, and the same options object then feeds
`useQuery`, `useSuspenseQuery`, and the imperative `queryClient` methods,
so the key and its data type can never drift apart. Because the returned
`queryKey` carries a type tag, `queryClient.getQueryData(options.queryKey)`
infers the stored data type instead of returning `unknown`. Component-level
overrides spread the factory result and add `select`, whose return type is
inferred from the transformation.

Example:
```ts
export function courseOptions(id: number) {
  return queryOptions({
    queryKey: ["courses", id],
    queryFn: () => fetchCourse(id),
    staleTime: 5_000,
  });
}

// In a component:
const { data } = useQuery(courseOptions(id));

// Imperatively, with inferred type Course | undefined:
const cached = queryClient.getQueryData(courseOptions(id).queryKey);

// With a component-level projection:
const { data: title } = useQuery({
  ...courseOptions(id),
  select: (course) => course.title,
});
```

Here: the factories are the natural bridge between the client seam and
TanStack Start's loaders, since a route loader can call
`queryClient.ensureQueryData(courseOptions(id))` and the component can call
`useSuspenseQuery(courseOptions(id))` against the same definition; one
factory per feature lives beside that feature's API functions in
`src/api/`.

Source: https://tanstack.com/query/latest/docs/framework/react/guides/query-options

## 6. `mutationOptions` for Mutations

The same factory pattern applies to mutations through `mutationOptions`, so
a feature exposes its mutations as typed definitions instead of inline
objects scattered across components.

Example:
```ts
export function createCourseMutation() {
  return mutationOptions({
    mutationKey: ["courses", "create"],
    mutationFn: (input: CourseCreate) => createCourse(input),
  });
}
```

Source: https://tanstack.com/query/latest/docs/framework/react/typescript

## 7. `skipToken` for Type-Safe Conditional Queries

When a query must wait for a precondition, passing `skipToken` in place of
the `queryFn` disables the query while keeping the types honest, which
avoids both the `enabled` flag's lie that the function might still run and
a non-null assertion inside the function.

Example:
```tsx
const { data } = useQuery({
  queryKey: ["courses", maybeId],
  queryFn: maybeId !== undefined ? () => fetchCourse(maybeId) : skipToken,
});
```

Source: https://tanstack.com/query/latest/docs/framework/react/typescript
