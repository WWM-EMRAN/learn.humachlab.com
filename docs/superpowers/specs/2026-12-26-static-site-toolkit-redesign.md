# HumachLearn Static-Site Redesign and Reimplementation

## Intent

Make HumachLearn feel like one carefully authored learning environment while retaining its static-site architecture and all current learning capabilities. The redesign should help three co-primary audiences—new learners, returning learners, and concept-seekers—move naturally between choosing a path, finding an answer, trying an idea, and applying what they learn.

## Goals

- Rebuild the visual and interaction layer across all active page families using the approved ink-and-signal identity.
- Make the four user jobs discoverable without treating every option as equally important on every page.
- Give the concept atlas a memorable, product-specific role without turning the whole site into a diagram or a card wall.
- Improve reading hierarchy, wayfinding, typography, interaction states, motion, asset quality, and responsive behavior.
- Preserve existing copy, URLs, working controls, learning logic, progress behavior, and static hosting.
- Use the named technologies where each provides a clear user benefit; keep the shipped bundle lean.

## Non-goals

- Convert the site to a React single-page application or change route URLs.
- Rewrite learning content or replace functioning simulations.
- Embed full tldraw or Excalidraw editing canvases.
- Add video or decorative WebGL solely to demonstrate a library.
- Make motion, color, or 3D the only way to understand content or complete a task.

## Anti-goals

- A generic education-SaaS template, an undifferentiated wall of rounded cards, or a background grid on every page.
- A beginner-only homepage that hides search and practice from experienced visitors.
- A search-first portal that leaves first-time learners unsure where to start.
- Requiring a learner to remember context while moving between a lesson, a visualization, and its reference.
- Scroll-jacking, auto-playing media, repeated entrance animations, decorative 3D, or interaction that fails when WebGL is unavailable.

## Confirmed product facts

- The user selected the static-first implementation approach.
- The user selected code-first implementation, followed by rendered-page critique and refinement.
- New learners, returning learners, and concept explorers are co-primary audiences.
- The first useful actions are choosing a path, finding an answer, trying a concept, and applying learning.
- The existing ink-and-signal identity remains binding.
- Existing routes, content, and functionality should be preserved.

## Approaches

1. **Static-first reimplementation with a small asset pipeline (selected).** Retain all HTML routes and existing page-specific scripts. Add a minimal local toolchain for fonts, optimized SVG, and route-specific visual modules. Use CSS for simple states, GSAP for intentional explanatory sequences, and Three.js only for a real 3D teaching need. Use tldraw to map information architecture and Excalidraw for selected authored diagrams; ship only optimized static exports. Defer Remotion until a real video feature is in scope. This achieves a full redesign without putting a large route migration at risk.
2. **React/Vite migration.** Component composition and motion would be easier to centralize, but migrating 1,391 existing routes and their scripts adds major behavior and deployment risk without being necessary for the visual redesign.
3. **Every library in the runtime.** Rejected because Motion and GSAP overlap, tldraw and Excalidraw are competing diagram editors, and Remotion is a video renderer. Including each in the deployed site would add weight and maintenance without solving a confirmed user need.

## Design direction

### Product-specific idea

HumachLearn is a **field guide to connected concepts**: learners can see a path, inspect a mechanism, and follow its relationships. The concept map is the signature artifact, not a decorative backdrop. Each page should make its task legible through structure, not through a generic “dashboard” of cards.

### Visual system

- **Palette:** retain ink navy `#0b1626` and raised ink `#14243a` for focused visualization surfaces; cobalt `#5b7cff` for primary actions and selected states; teal `#52ddca` for progress, relationships, and active learning structure; coral `#ef805d` only for occasional caution or contrast. Keep reading canvases calm and readable in both light and dark themes.
- **Color roles:** establish primitive, semantic, and component token layers. Components should use semantic roles instead of embedding raw colors. Use the dark ink surface where it carries focus (atlas, code, selected interactive stage), not as a blanket dark coating over long-form reading.
- **Typography:** self-host the **Recursive** variable family through Fontsource. Use its more open proportional form for interface and prose and its mono axis for code/data. Tune weight and width deliberately; body text remains comfortably readable with a measure around 60–75 characters.
- **Material language:** precise lines, small map-like relationship cues, and a few deep ink “work surfaces.” Use borders, labels, and numbering only when they explain hierarchy, sequence, state, or evidence. Avoid blanket gradients, uniform shadows, and identical card treatment.
- **Icons and diagrams:** use the existing authored SVG assets or small original SVGs with accessible names where interactive; no emoji icons. Export selected authored diagrams to SVG and optimize with SVGO.

### Information architecture

- Keep the current routes and deep links.
- Make the persistent header predictable: Learn, Explore, Reference, Lab, and Projects as the primary destinations; keep About available in the footer and existing routes; retain global search and theme controls.
- Use active navigation and breadcrumbs to show location. Keep the command/search affordance available across page families.
- Let existing page families preserve their specialist controls rather than forcing a common hero or a common card grid onto them.

### Homepage: first viewport and visitor path

At desktop widths, the first viewport pairs a concise learning proposition and immediate route choice with the live concept-map preview. The map is a substantive SVG interaction/preview on a deep ink surface; it is not a stock hero illustration. The first actions are visibly grouped into **Choose a path**, **Find a concept**, and **Try or apply**. A “resume learning” affordance appears only when local progress exists; it never displaces the new-learner route.

At narrow widths, stack the proposition and actions before the map; keep each action large enough to tap, and avoid shrinking the atlas into an unreadable thumbnail. Below the hero, order content by learner intent: guided starts, how learning progresses, hands-on exploration, applied projects, and deep reference. Group detailed options progressively instead of presenting every destination at once.

### Page-family composition

- **Learn and course directories:** route choice first; show level, time/sequence, and the next step clearly. Preserve course outlines and completion states.
- **Learning paths:** show the route as a meaningful sequence, with progress and a compact sticky rail that becomes an inline navigator on small screens.
- **Lessons:** prioritize reading and comprehension. Keep a clear section outline, useful code/visual examples, and adjacent next/back navigation. Interactive media stays inside the reading flow and never obscures text.
- **Explore and Concept Atlas:** put search and relationship navigation first. Keep the atlas as an explorable map with a useful inspector and non-color-only state cues.
- **Reference and model pages:** emphasize fast retrieval, scannable hierarchy, search/filter clarity, and links back to a learning path or relevant practice.
- **Labs and challenges:** frame the work as a loop—set up, change, observe evidence, interpret. Controls and outputs should be visually distinct without hiding the explanation.
- **Projects:** make task sequence, validation, save/progress state, and submission/report feedback obvious. Use project-specific layouts where the workflow requires them.
- **About, resources, 404, and legacy redirects:** use the shared shell and typography, with structures appropriate to a short explanation, resource list, recovery page, or redirect. Preserve redirect behavior.

## Motion and interaction

- Use **GSAP** for a small number of authored educational sequences: concept relationships appearing in order, a learner-triggered mechanism transition, or a clear state change in a lab. Use it only where time and spatial continuity explain something.
- Use CSS transitions for ordinary focus, selected, hover, and disclosure states. Do not also ship Motion for the same motion jobs.
- Make content visible before animation. Reduced-motion mode skips nonessential choreography and immediately shows the final state.
- No automatic scroll-triggered cascade on every section, no animated layout dimensions, and no infinite ambient motion.
- Provide visible keyboard focus, meaningful labels, 44px-class touch targets, and state cues that do not depend on color alone.

## 3D, diagrams, and media

- Keep the existing SVG Concept Atlas as the accessible, fast default. Do not convert its core navigation into WebGL.
- Audit existing visual lessons for a concept where 3D is essential (a candidate is comparing projection/embedding geometry). If justified, build one Three.js module that loads only on that route, supports pointer and keyboard controls, respects reduced motion, and includes a 2D/static explanation fallback. If the audit cannot justify a 3D lesson, do not ship Three.js.
- Use tldraw for internal information-architecture or interaction-flow maps, not as a required client-side dependency. Use Excalidraw for selected static explanatory diagrams when its sketch vocabulary fits; export SVG and run SVGO. Existing high-quality diagrams need not be replaced just to use these tools.
- Remotion is deferred: no video workflow or media source is part of the confirmed product scope. It can be reconsidered for a user-requested explainer or generated lesson video.

## Runtime and asset architecture

- Add a small npm manifest and lockfile for reproducible asset tooling only; the deployed product remains static HTML/CSS/JS.
- Bundle Fontsource Recursive locally and load only the required variable font files/weights.
- Bundle GSAP in one shared visual module only if needed; keep Three.js as a separate route-level bundle with lazy loading.
- Use SVGO on new/changed SVG assets with explicit review so optimization does not remove titles, accessibility labels, or useful IDs.
- Do not bring in React, a route framework, or multiple overlapping animation runtimes.
- Preserve existing site scripts and load order; add progressive enhancement so a failed enhancement leaves useful content and controls available.

## Validation and acceptance

- Inventory route count, content, local links, scripts, and representative interactions before changes; compare after changes.
- Review representative pages from every active family at 375, 768, 1024, and 1440 CSS-pixel widths.
- Check light/dark/system themes, keyboard-only navigation, visible focus, zoom/reflow, reduced motion, and no horizontal overflow.
- Verify the homepage atlas, progress-resume conditional, search, a lesson, a lab, a project, and any 3D fallback.
- Record bundle sizes and ensure optional Three.js code is not loaded on unrelated routes.
- Run the existing automated suite, add targeted regression checks for route behavior and major design contracts, and capture rendered pages before shipping.

## Open decisions for the builder

- Choose the specific Three.js lesson only after inspecting existing visual content; omit it if there is no clear instructional gain.
- The user has not ranked the four first actions; preserve them as co-primary while using page context to determine local emphasis.
- No video feature is confirmed; Remotion remains out of the initial implementation.
- External claims, testimonials, and performance numbers must not be invented.
