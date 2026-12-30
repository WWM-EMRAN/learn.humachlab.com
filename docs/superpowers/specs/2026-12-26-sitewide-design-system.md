# HumachLearn Site-Wide Design System

## Intent

Extend the user-approved ink, cobalt, teal, and restrained coral visual language across HumachLearn so the homepage and every active page family feel like one product. The site serves learners moving between guided study, concept exploration, deep reference, interactive labs, and applied projects; each family should make its own task clear while sharing visual identity.

## Goals

- Carry the approved theme into the homepage and all active page families.
- Use a shared visual system for color, typography, borders, focus, and responsive behavior.
- Give page families appropriate compositions instead of forcing a single layout everywhere.
- Preserve existing copy, routes, controls, and interactions.
- Keep existing light/dark/system theme switching and reduced-motion/accessibility behavior.

## Non-goals

- Rewrite lesson content or alter curriculum.
- Change route structure, JavaScript behavior, or product functionality.
- Convert the static site to a framework or touch legacy redirect behavior.
- Replace the concept atlas or other existing visualizations.

## Constraints

- The site is static HTML with a shared `assets/css/humachlearn.css`; most active pages load it.
- Keep all project changes under `learn.humachlab.com/`.
- No new dependency.
- Preserve the currently approved “ink + signal” direction: deep navy surfaces, cobalt for primary/action states, teal for progress/structure, coral used sparingly.
- Keep both light and dark themes usable; navigation rails may remain dark as a stable wayfinding surface.

## Approaches

1. **Shared design system plus page-family styling (selected).** Use the common stylesheet and existing semantic classes to redesign the homepage, mode pages, paths, lessons, directories, labs, and projects while preserving markup where possible. This is consistent, scoped, and avoids repetitive HTML edits.
2. **Rewrite every HTML route individually.** Rejected because 1,385 routes include many generated lessons; it would create drift and risk content or link regressions.
3. **Only style top-level pages.** Rejected because it would leave the underlying learning and practice experience visually inconsistent.

## Design

- **Color:** ink navy `#0b1626`, raised navy `#14243a`, cobalt `#5b7cff`, signal teal `#52ddca`, coral `#ef805d`; retain the existing theme variables so light and dark modes remain supported.
- **Type:** keep the existing system sans stack; use compact, strong headings and readable body copy rather than introducing font dependencies.
- **Layout:** homepage keeps a split text/concept-atlas hero, then mode selection, learning rhythm, featured experiences, projects, labs, and reference entry points. Learning paths use the approved sequence and progress rail. Lessons use section navigation and a reading column. Directories, atlas, labs, and projects keep their task-specific controls and content, restyled with the same surfaces and hierarchy.
- **Principles:** content first; clear wayfinding; surfaces distinguish navigation, reading, and interactive work; motion is quiet and respects reduced motion; maintain keyboard focus and responsive layouts.

## What remains to the builder

Apply the system through shared CSS and only make HTML changes where the homepage or a page-family structure cannot express the approved composition. Verify representative page families in both themes and at responsive widths; run the full existing test suite and route/reference checks.
