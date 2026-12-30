# Cinematic Web Design Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a portable OpenCode-discoverable skill that dynamically finds suitable free web themes and guides original cinematic website design without fixing a theme in advance.

**Architecture:** Store the skill in the global OpenCode skills directory as a standard Agent Skills folder. Keep the main workflow in `SKILL.md`, catalog URLs and dynamic lookup rules in a small reference file, and three qualitative test prompts in `evals/evals.json`.

**Tech Stack:** Markdown, YAML frontmatter, JSON; browser-based reference inspection.

**Spec:** `docs/superpowers/specs/2026-12-27-cinematic-web-design-skill.md`

## Global Constraints

- Do not bake in any specific theme, template name, or chosen visual direction.
- Dynamically re-check all three supplied catalogs and confirm current free status at the time of use.
- Do not copy template code, images, video, graphics, text, or distinctive page composition.
- Preserve the existing project's routes, content, interactions, architecture, and approved identity unless explicitly asked otherwise.
- Keep legibility, responsive behavior, keyboard access, reduced motion, performance, and progressive enhancement as design requirements.
- Make the skill directory portable and free of runtime-specific dependencies.
- Make no changes to HumachLearn itself as part of skill creation.

## Review Focus

- **Catalog unavailable or stale:** the skill must report the limitation and avoid invented listings. Test in Task 1 and Task 3.
- **Unclear free status:** the skill must omit or clearly mark the uncertain candidate, not imply it is free. Test in Task 1 and Task 3.
- **Template-copy request:** the skill must translate broad visual traits into original design rather than copy protected expression. Test in Task 1 and Task 3.
- **Existing project constraints:** the skill must inspect the project and preserve behavior before visual implementation. Test in Task 1 and Task 3.
- **Motion/3D unavailable or reduced:** the skill must keep content usable without motion/WebGL and respect reduced-motion preferences. Test in Task 1 and Task 3.

---

### Task 1: Define and baseline skill evaluations

**Files:**
- Create: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design\evals\evals.json`
- Create: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design-workspace\iteration-1\` (evaluation outputs only; sibling to the skill folder)

**Interfaces:**
- Produces: three realistic prompts and baseline outputs for fresh-context agents without the skill.

- [x] **Step 1: Write three evaluation prompts** in `evals/evals.json`: (a) dynamically shortlist free references for a new site, (b) adapt a cinematic direction in an existing static site while preserving behavior and reduced-motion support, and (c) respond to a request to copy one template exactly.
- [x] **Step 2: Run each prompt without the skill** in a fresh context and save the output under `cinematic-web-design-workspace/iteration-1/<eval-id>/without_skill/`.
- [x] **Step 3: Record concrete baseline misses** for dynamic free-status verification, originality, preservation constraints, and approval before broad changes.

### Task 2: Write the portable skill and catalog reference

**Files:**
- Create: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design\SKILL.md`
- Create: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design\references\free-theme-catalogs.md`

**Interfaces:**
- Consumes: the three catalog URLs from the approved spec.
- Produces: skill ID `cinematic-web-design`, discoverable by OpenCode globally and copyable to another compatible Agent Skills runtime.

- [x] **Step 1: Write `references/free-theme-catalogs.md`** with only the three catalog URLs, live-inspection guidance, free-status evidence rules, and fallback behavior when a catalog cannot be inspected.
- [x] **Step 2: Write `SKILL.md`** with triggers for cinematic, animated, template-inspired, or reference-led website design; a project-first preservation workflow; dynamic theme discovery; originality boundaries; user approval points; and responsive/accessibility/performance verification.
- [x] **Step 3: Validate the skill folder**: `SKILL.md` frontmatter has a portable kebab-case name and useful trigger description; all references resolve; JSON evals parse; no fixed theme names or copied template assets are embedded.

### Task 3: Verify skill behavior against baselines

**Files:**
- Modify: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design\SKILL.md` (only if evaluation reveals a specific failure)
- Create: `C:\Users\aliem\.config\opencode\skills\cinematic-web-design-workspace\iteration-1\` (evaluation outputs only; sibling to the skill folder)

**Interfaces:**
- Consumes: all three prompts from Task 1 and the skill from Task 2.
- Produces: three fresh-context outputs demonstrating the skill's behavior.

- [ ] **Step 1: Run each evaluation prompt with the skill loaded** in a fresh context and save outputs under `cinematic-web-design-workspace/iteration-1/<eval-id>/with_skill/`.
- [x] **Step 2: Compare the written skill against baseline gaps** for factual free-status checks, theme neutrality, originality, preservation, approval behavior, and accessible fallback. (Fresh-context runs with the skill were not available in this execution; no behavioral pass is claimed.)
- [ ] **Step 3: Make only evidence-driven wording fixes** for observed failures, then rerun the affected evaluation.
- [ ] **Step 4: Report the skill path, portability, and evaluation results**; do not modify the HumachLearn site.
