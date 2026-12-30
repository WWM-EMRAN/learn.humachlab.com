# HumachLearn Static Redesign Implementation Plan

> **For implementation:** use the `executing-plans` skill and follow each task in order. Keep the site static-first; do not migrate to a framework.

**Goal:** Reimplement the HumachLearn visual system across its active page families while preserving all existing routes, learning content, and interactions.

**Architecture:** Retain the existing HTML/CSS/JavaScript site. Use shared CSS tokens and shell patterns for broad consistency, targeted HTML changes for shared navigation and representative family layouts, and route-specific enhancement modules only where necessary. Add a minimal npm toolchain for local fonts/SVG/build verification; the deployed site remains static. Ship GSAP only for demonstrated educational sequences and Three.js only if the content audit proves a clear teaching benefit.

**Tech Stack:** Static HTML, CSS, browser JavaScript, Python `unittest`, npm tooling, Fontsource Recursive, SVGO; optional GSAP and Three.js subject to the audit gates below.

## Scope and execution rules

- Work in small verified batches. Do not mass-rewrite generated lesson/model pages or edit all 1,391 routes by hand.
- Preserve each page's existing script order, IDs, data attributes, URL, and interaction contract unless a targeted regression test proves the change safe.
- Start every batch with a failing or missing regression test where practical; run the relevant suite after each batch.
- Build a route inventory before changing markup. Classify every active route, identify shared templates and exceptions, and keep a before/after report.
- If no justified 3D use case is found, omit Three.js and its implementation task. This is an intentional pass condition, not unfinished work.
- Do not add GSAP unless a concrete existing interaction is selected and its final state works without animation.
- Visual review is code-first and performed against rendered pages; do not create a separate comp gate.

## Task 1: Capture baseline and route-family inventory

**Files:**
- Create: `tests/test_site_integrity.py`
- Create: `docs/superpowers/plans/humachlearn-route-inventory.json`
- Existing: `tests/test_visual_system.py`

1. Add tests for HTML route count stability, local link targets, shared CSS references, and required page-family landmarks. Make tests report actionable paths rather than failing with a generic assertion.
2. Build a deterministic inventory of all HTML files excluding `.superpowers/` drafts. Record route, title, shared stylesheet/script references, likely family, and presence of inline scripts/interactive landmarks.
3. Record current route totals and missing CSS references. Treat the already identified 15 model pages without `assets/css/humachlearn.css` as explicit legacy exceptions to investigate, not automatically as broken.
4. Save a baseline interaction checklist for homepage progress/search/theme, course/path navigation, a lesson completion/check, atlas/search, one lab's controls, and one project flow.
5. Run `python -m unittest discover -s tests` and store the output in the plan notes or inventory metadata.

**Acceptance:** The inventory is repeatable, excludes brainstorm mockups, identifies real outliers, and establishes route/interaction baselines before implementation.

## Task 2: Establish the local asset toolchain

**Files:**
- Create: `package.json`
- Create: `package-lock.json`
- Create: `scripts/optimize-svg.mjs`
- Create: `scripts/check-assets.mjs`
- Update: `.gitignore` (only if one exists; do not add broad ignores)

1. Add only the minimum pinned dependencies required for Fontsource Recursive and SVGO. Do not add a frontend framework or animation library yet.
2. Add an SVG optimization script with explicit input/output paths and safe defaults that preserve `<title>`, `<desc>`, accessibility attributes, and IDs used by CSS/JS.
3. Add a check script that verifies local font and SVG references resolve and that optimized SVGs remain parseable.
4. Run `npm install`, then the asset checks. Keep `node_modules` out of deployed assets.

**Acceptance:** `npm ci` succeeds from the lockfile; the toolchain has no runtime impact on pages that do not load the assets.

## Task 3: Consolidate the shared visual tokens and baseline accessibility

**Files:**
- Update: `assets/css/humachlearn.css`
- Update: `assets/js/site.js`
- Update: `tests/test_visual_system.py`
- Add only if needed: `assets/fonts/` (locally bundled Recursive files)

1. Add tests for the approved ink/cobalt/teal/coral palette, both themes, typography roles, focus visibility, reduced motion, and minimum 44px interaction target sizing for primary controls.
2. Refactor the current repeated/overridden root declarations into primitive, semantic, and component token layers. Keep compatibility aliases for existing page-family CSS so this is a safe migration, not a one-shot selector rename.
3. Preserve light, dark, and system preference behavior. Verify persisted theme selection and first-paint behavior using existing `site.js` before changing it.
4. Add locally served Recursive variable font files and declarations only after confirming the selected Fontsource package/license and required axes. Use proportional text for prose/UI and mono for code; retain system fallbacks.
5. Establish consistent focus-visible, disabled, active, hover, and selected states. Respect reduced motion globally and do not hide content before animation.
6. Remove blanket background grid/ambient decoration where it conflicts with the spec; retain only meaningful, bounded visual surfaces such as the atlas.

**Acceptance:** Existing nine visual tests plus new token/accessibility tests pass; theme switching, keyboard focus, and content visibility remain correct.

## Task 4: Rebuild the shared site shell and navigation

**Files:**
- Update shared-shell markup in active HTML pages using a deterministic script or explicit batches
- Update: `assets/css/humachlearn.css`
- Update: `assets/js/site.js`
- Create/update: `tests/test_site_integrity.py`

1. Inventory the exact existing header/footer variants and active-nav logic; add representative markup fixtures before standardizing.
2. Implement the agreed primary destinations (Learn, Explore, Reference, Lab, Projects), global search/command affordance, theme control, mobile navigation, breadcrumbs, and About/footer route.
3. Preserve deep links and route-relative URL correctness. Do not assume every page is at the same directory depth.
4. Make mobile navigation keyboard-operable with correct expanded state, Escape/close behavior, and focus handling. Keep native links functional without JavaScript.
5. Roll out shell changes in controlled groups, run the link/path checker, and compare affected HTML counts with the inventory.

**Acceptance:** All sampled routes have working navigation in desktop/mobile layouts; no local links are broken; keyboard operation is verified.

## Task 5: Recompose the homepage around learner intent

**Files:**
- Update: `index.html`
- Update: `assets/css/humachlearn.css`
- Update: `assets/js/atlas.js` (only if required to support existing data/state)
- Update: `tests/test_visual_system.py`
- Add: `tests/test_homepage_contract.py`

1. Add tests for the primary first-visit actions, SVG atlas presence, semantic links, and conditional resume behavior.
2. Implement the desktop split between a concise proposition/action area and a meaningful SVG concept-map preview on a focused ink surface.
3. Group actions as Choose a path, Find a concept, and Try or apply. Keep the first-time path choice visible regardless of stored progress.
4. Show resume only when valid local progress exists; test empty, valid, stale, and malformed storage states. Do not invent a backend/account promise.
5. Reorder the below-fold sections as guided starts, learning progression, exploration/practice, projects, and reference. Use differentiated layout treatments rather than repeating one card pattern.
6. On narrow screens, put proposition/actions first and give the atlas enough space to read and operate.

**Acceptance:** Homepage tests pass with and without local progress; links resolve; atlas remains usable and legible at 375px and desktop widths.

## Task 6: Apply family-specific layouts to directories, paths, lessons, and reference

**Files:**
- `learn/` directory pages
- learning path pages (enumerated in the route inventory)
- `learning-hub/` and `learning-hub/lessons/`
- `reference/`, `models/`, and relevant `resources/` pages
- `assets/css/humachlearn.css`
- Add/update family contract tests under `tests/`

1. Add tests for one route from each family, covering required navigation/outline/metadata landmarks without asserting incidental class names.
2. Update directories to emphasize search, taxonomy, level/sequence, and an obvious next step.
3. Update learning paths with a meaningful sequence/progress view and a responsive inline/sticky navigator as appropriate.
4. Update lessons for readable measure, section outline, code/visual examples, completion/check states, and adjacent lesson navigation. Preserve existing lesson content and scripts.
5. Update reference/model pages for retrieval, scanability, and relevant links back to learning/practice.
6. Handle the 15 model pages lacking the shared stylesheet as a distinct compatibility batch after inspecting their styles and script assumptions. Add the shared system only if it does not regress embedded visualizations.

**Acceptance:** Each family has a verified representative route; page-specific controls still work; no content or URLs are lost.

## Task 7: Apply family-specific layouts to Explore, labs/challenges, and projects

**Files:**
- `explore/` including `explore/atlas.html`
- `explore/experiences/` (enumerated by inventory)
- `labs/` and `labs/challenges/`
- `projects/`
- `assets/css/humachlearn.css`
- Relevant existing scripts and family tests

1. Add tests for atlas search/selection, a representative lab control/output, a challenge feedback state, and project progression/save/validation state.
2. Make Explore/Atlas prioritize search and relationship navigation, with a useful inspector and non-color-only states.
3. Make labs present a clear setup → change → observe → interpret loop while preserving the existing simulation and data behaviors.
4. Make project workflows clarify tasks, validation, progress/save state, and feedback without falsely implying server submission where none exists.
5. Treat each high-interaction lab's existing DOM contract as a compatibility boundary; change presentation around it before changing its internals.

**Acceptance:** The selected interaction suite passes before/after visual changes; all controls are usable by keyboard and at narrow widths.

## Task 8: Audit and implement purposeful motion/diagram enhancements

**Files:**
- Create only if approved by audit: `assets/js/learning-motion.js`
- Create only if justified: route-specific module and fallback assets
- Update: `assets/css/humachlearn.css`
- Update: `scripts/optimize-svg.mjs`
- Add/update: interaction and reduced-motion tests

1. Review existing visual lessons and select at most one sequence where motion communicates a mechanism or state transition. Document the specific user learning gain.
2. If selected, add GSAP as a pinned dependency and load its module only on relevant pages. Keep the final explanatory state available without GSAP and skip choreography under reduced motion.
3. Audit for a genuinely 3D-essential concept. If none exists, record “no Three.js shipped” and continue. If one exists, add one route-level lazy module with keyboard/pointer interaction, a static/2D fallback, and a tested no-WebGL path.
4. Use tldraw only for internal information architecture/flow artifacts. Use Excalidraw only for selected authored static diagrams; export, optimize, and review the SVG. Do not add either editor to the page runtime.
5. Defer Remotion; no video runtime or generated video asset is in scope.

**Acceptance:** No optional dependency loads on unrelated routes; reduced-motion/static fallback paths are tested; any animation has an explanatory purpose.

## Task 9: Responsive, accessibility, and visual verification

**Files:**
- Update/add: `tests/test_site_integrity.py`
- Update/add: family contract tests
- Update: `VALIDATION.json` only if its schema and purpose require it

1. Run all automated tests and inventory/link checks.
2. Render representative pages from every active family at 375, 768, 1024, and 1440 CSS-pixel widths. Use the available in-app browser/Playwright tooling; if unavailable, record that limitation and use a local browser capture workflow.
3. Check light/dark/system themes, keyboard-only operation, visible focus, 200% zoom/reflow, reduced motion, touch sizing, and horizontal overflow.
4. Capture and review homepage, path, lesson, atlas, reference/model, lab, challenge, project, and 404 pages. Fix observed issues in grouped batches and re-run affected checks.
5. Compare route totals, local-link failures, content/interaction checklist, and script references with Task 1 baseline.
6. Record transferred asset and optional chunk sizes; verify no Three.js bundle is requested on unrelated routes.

**Acceptance:** All family representatives render cleanly at target widths; interaction checklist is preserved; route/link counts have no unexplained regressions; automated tests pass.

## Task 10: Final documentation and handoff

**Files:**
- Update: `docs/superpowers/specs/2026-12-26-static-site-toolkit-redesign.md` only if implementation decisions materially differ
- Update: `docs/superpowers/plans/2026-12-26-humachlearn-static-redesign.md`
- Optional: add concise `README` asset-tooling instructions if the repository has a suitable README

1. Document actual build/check commands and any optional dependency decision.
2. Record page-family coverage, representative routes tested, viewport/theme/accessibility checks, and known limitations.
3. Do not claim complete route-by-route manual visual review if only representative pages and automated inventory checks were performed.
4. Run the full final suite once more and report exact output.

**Acceptance:** A maintainer can reproduce asset checks and tests; the handoff distinguishes verified coverage from untested pages.

## Completion gate

- [ ] Existing route URLs and learning content preserved.
- [ ] All active page families covered by shared patterns plus explicit exceptions.
- [ ] Homepage supports new, returning, and concept-seeking visitors.
- [ ] Light, dark, system, keyboard, reduced-motion, and responsive behavior verified.
- [ ] Existing learning interactions and progress states verified.
- [ ] Asset dependencies are local, pinned, and justified; optional code stays route-scoped.
- [ ] Automated suite and route/link checks pass.
- [ ] Rendered-page review evidence and known limitations recorded.
