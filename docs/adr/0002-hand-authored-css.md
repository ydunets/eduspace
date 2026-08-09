# Hand-authored CSS rather than a utility framework or component library

The TanStack Start scaffold ships Tailwind by default and its `--no-tailwind`
flag is deprecated, so avoiding it required selecting the `--blank` preset
deliberately. Styling is hand-authored CSS with a custom-property token layer,
and Radix headless primitives are used only for dialog, popover and combobox,
where accessible behaviour is genuinely difficult to write correctly.

## Considered Options

- **Tailwind.** Appears in more job descriptions than hand-written CSS, which is
  a real cost of this decision and the reason it is recorded rather than
  assumed.
- **shadcn on Tailwind and Radix.** The fastest route to a competent-looking
  interface, and rejected for exactly that reason, since an interface
  indistinguishable from every other shadcn application evidences nothing.

## Consequences

The CSS material in the reference library becomes usable rather than
ornamental, and current CSS features such as container queries, `:has()`,
cascade layers, subgrid, `color-mix()` and view transitions are available as
differentiators precisely because most candidates delegate them. Accessibility
is not traded away, because the three components where hand-rolling it reliably
fails are delegated to Radix. The cost is time: every component is written
rather than installed.
