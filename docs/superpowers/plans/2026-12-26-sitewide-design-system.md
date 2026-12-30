# HumachLearn Site-Wide Design System Implementation Plan

> **For agentic workers:** This work is being implemented inline in this session; follow the tasks in order and use test-first changes.

**Goal:** Extend the approved ink-and-signal design language to the homepage and all active HumachLearn page families without changing their content or behavior.

**Architecture:** Build on the static site’s existing semantic HTML classes and shared `assets/css/humachlearn.css`. Keep typography and color tokens unified while giving each family its own layout treatment; avoid mass-editing generated HTML.

**Tech Stack:** Static HTML, CSS, Python `unittest`, Chromium via the in-app browser.

**Spec:** `docs/superpowers/specs/2026-12-26-sitewide-design-system.md`

## Global Constraints

- Keep all changes under `learn.humachlab.com/`.
- No new dependencies or JavaScript behavior changes.
- Preserve existing copy, routes, interactions, light/dark/system preference, keyboard focus, and reduced-motion behavior.
- Keep legacy model redirect pages unchanged.

## Review Focus

- Homepage concept-atlas initialization and its existing links; verify no console errors and that the atlas remains visible.
- Shared CSS effects on the many active HTML routes; verify the common theme remains readable and controls remain styled.
- Narrow viewports; verify no horizontal overflow in the homepage, lessons, directories, labs, and projects.
- Both theme selections; verify the ink rails and content surfaces remain legible in light and dark.
- Lesson/lab controls; verify styles do not hide or disable existing interactive elements.

---

### Task 1: Add site-wide visual contract coverage

**Files:**
- Modify: `tests/test_visual_system.py`
- Modify: `assets/css/humachlearn.css`

- [ ] Add failing assertions for the homepage composition selectors and shared visual rules for mode pages, lesson pages, directories, labs, and projects.
- [ ] Run `python -m unittest discover -s tests` and confirm the new assertions fail because the rules are not yet present.
- [ ] Add the smallest shared CSS layer needed to satisfy the visual contract, retaining existing theme tokens.
- [ ] Run `python -m unittest discover -s tests` and confirm it passes.

### Task 2: Redesign the homepage within the shared theme

**Files:**
- Modify: `assets/css/humachlearn.css`
- Test: `tests/test_visual_system.py`

- [ ] Add/extend homepage visual assertions for the split hero, connected-concepts atlas panel, mode choices, and consistent card/section surfaces.
- [ ] Run the focused visual test and confirm it fails.
- [ ] Implement the homepage treatment using existing `index.html` content and markup; make only minimal HTML edits if required by a missing wrapper.
- [ ] Run the focused test and inspect the homepage in the browser at desktop and narrow widths.
- [ ] Verify atlas initialization, theme controls, primary links, and browser console.

### Task 3: Apply the shared design language to page families

**Files:**
- Modify: `assets/css/humachlearn.css`
- Test: `tests/test_visual_system.py`

- [ ] Add failing visual assertions for mode heroes, learning paths, lesson navigation, directories/atlas, labs, and project pages.
- [ ] Run the focused test and confirm it fails.
- [ ] Apply consistent typography, surfaces, controls, navigation, section hierarchy, and responsive rules to those existing page-family classes.
- [ ] Run the focused test and inspect representative pages in each family.

### Task 4: Responsive and regression verification

**Files:**
- Modify: `tests/test_visual_system.py` only if an observed regression needs a regression test.

- [ ] Run `python -m unittest discover -s tests` and record the result.
- [ ] Use the browser to verify homepage, learning path, course lesson, Learning Hub, Concept Atlas, one lab, and one project in light and dark themes.
- [ ] Verify narrow-width layouts and check browser console errors.
- [ ] Audit active HTML route count and local stylesheet/link references without changing legacy redirects.
- [ ] Review the final diff for accidental content, route, or script changes.
