# Modern CSS Fundamentals Reference

This document follows Kevin Powell's Modern CSS Fundamentals course. The
course site at https://css-fundamentals.kevinpowell.co/ describes the goal
as learning the systematic principles behind modern CSS, not only how
features work but why the language behaves as it does; the lessons
themselves are hosted on Frontend Masters, so this document is structured by
the companion repository at
https://github.com/kevin-powell/modern-css-fundamentals-project-progress,
whose twelve numbered folders (fetched on 2026-08-08) give one starter
state per lesson so a learner can join at any point. The explanations below
are grounded in that lesson list and in standard modern CSS knowledge,
stated in original wording; the per-topic links point to the corresponding
repository folder.

**Here:** This project has not yet chosen its styling approach, and that
remains an open decision for slice 2. These fundamentals apply regardless
of the choice, because utility frameworks, CSS modules, and plain
stylesheets all compile down to the same layout, cascade, and rendering
model described here.

## 1. The Box Model

Every element is a box composed of content, padding, border, and margin,
and the `box-sizing` property decides whether a declared width includes
padding and border. Modern CSS sets `box-sizing: border-box` globally so
that declared sizes mean the visible box, and it treats margin as the space
between boxes rather than part of them, including the collapsing behavior
of adjacent vertical margins.

Example:
```css
*,
*::before,
*::after {
  box-sizing: border-box;
}
.card {
  width: 20rem;      /* includes padding and border */
  padding: 1rem;
  border: 1px solid;
}
```

Folder: [02-the-box-model](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/02-the-box-model)

## 2. Background Images and Gradients

Backgrounds layer inside the element's box: multiple images and gradients
stack in one declaration, with position, size, and repeat controlled per
layer. A gradient is an image, not a color, so it participates in the same
layering, and `background-size: cover` with `background-position` handles
the common hero-image case without distortion.

Example:
```css
.hero {
  background-image:
    linear-gradient(rgb(0 0 0 / 0.5), rgb(0 0 0 / 0.5)),
    url("hero.webp");
  background-size: cover;
  background-position: center;
}
```

Folder: [03-background-images-and-gradients](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/03-background-images-and-gradients)

## 3. Getting Started with Grid

Grid is a two-dimensional layout system in which the container defines
tracks and the children occupy cells. The `fr` unit distributes remaining
space, `repeat()` compresses track lists, and `minmax()` bounds a track
between a floor and a ceiling; together with `auto-fit` these produce
responsive layouts that need no media queries at all.

Example:
```css
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
  gap: 1rem;
}
```

Folder: [04-getting-started-with-grid](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/04-getting-started-with-grid)

## 4. Alignment, Justification, and Axes

Alignment in both grid and flexbox is governed by two axes: `justify-*`
properties act along the inline axis and `align-*` properties along the
block axis. The `-content` variants distribute the tracks or lines
themselves, the `-items` variants set the default for every child, and the
`-self` variants override one child. Understanding which axis a property
targets removes the guesswork that older layout methods required.

Example:
```css
.toolbar {
  display: flex;
  justify-content: space-between; /* inline axis */
  align-items: center;            /* block axis */
}
```

Folder: [05-alignment-justification-and-axes](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/05-alignment-justification-and-axes)

## 5. Media Queries

A media query applies a block of rules conditionally, and the modern
discipline is mobile-first: the base styles serve small screens, and
`min-width` queries layer enhancements as space grows. Breakpoints are
chosen where the content breaks rather than at device names, and queries
remain rare when intrinsic techniques such as the grid pattern above absorb
most of the responsiveness.

Example:
```css
.layout {
  display: block;
}
@media (min-width: 45em) {
  .layout {
    display: grid;
    grid-template-columns: 1fr 3fr;
  }
}
```

Folder: [06-media-queries](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/06-media-queries)

## 6. Responsive Type

Typography scales with relative units: `rem` ties sizes to the user's
preferred base size, which respects accessibility settings that pixels
ignore, and `clamp()` lets a font size grow fluidly between a minimum and a
maximum without any media query. Line length and line height are part of
the same system, since readable measure matters more than any specific
pixel value.

Example:
```css
h1 {
  font-size: clamp(1.75rem, 4vw + 1rem, 3rem);
  line-height: 1.1;
}
```

Folder: [07-responsive-type](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/07-responsive-type)

## 7. Position Absolute

An absolutely positioned element is removed from normal flow and placed
relative to its containing block, which is the nearest ancestor with a
`position` other than `static`. The working pattern is therefore a pair:
the parent declares `position: relative` to become the frame, and the child
declares `position: absolute` with inset properties. The technique is for
decorative overlays and badges, not for general layout, which grid and
flexbox own.

Example:
```css
.card {
  position: relative;
}
.card-badge {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
}
```

Folder: [08-position-absolute](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/08-position-absolute)

## 8. Pseudo-elements

The `::before` and `::after` pseudo-elements generate boxes that belong to
an element but appear in no markup, and they require the `content`
property to render at all. They carry decorative work, such as accent
lines, overlays, and icons, so that the HTML stays semantic and the
decoration stays in the stylesheet where it can change freely.

Example:
```css
.section-title::after {
  content: "";
  display: block;
  width: 3rem;
  height: 0.25rem;
  background: var(--accent);
}
```

Folder: [09-pseudo-elements](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/09-pseudo-elements)

## 9. Animations

A keyframe animation names a sequence of states with `@keyframes` and
attaches it to an element through the `animation` shorthand, which bundles
duration, timing function, delay, iteration count, and fill mode. Where a
transition reacts to a state change, an animation runs on its own
schedule; respecting the `prefers-reduced-motion` media feature is part of
the modern baseline.

Example:
```css
@keyframes fade-up {
  from { opacity: 0; translate: 0 1rem; }
  to   { opacity: 1; translate: 0 0; }
}
.card {
  animation: fade-up 300ms ease-out both;
}
@media (prefers-reduced-motion: reduce) {
  .card { animation: none; }
}
```

Folder: [10-animations](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/10-animations)

## 10. Transforms and Opacity

Transforms move, scale, and rotate elements without affecting layout, and
opacity fades them, which is exactly why the pair dominates animation:
both are handled by the compositor, so animating them stays smooth where
animating layout properties such as `width` or `top` causes reflow and
jank. Hover states, entrance effects, and micro-interactions therefore
prefer `transform` and `opacity` over any layout-affecting property.

Example:
```css
.tile {
  transition: transform 150ms ease, opacity 150ms ease;
}
.tile:hover {
  transform: translateY(-0.25rem) scale(1.02);
}
```

Folder: [11-transforms-opacity](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/11-transforms-opacity)

## The Project Thread

The repository's first and last folders frame the lessons: folder
[01-project-setup](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/01-project-setup)
holds the starting point, and folder
[12-final-version](https://github.com/kevin-powell/modern-css-fundamentals-project-progress/tree/main/12-final-version)
holds the finished result with every technique applied, so the two ends of
the repository show the cumulative effect of the ten topics above.
