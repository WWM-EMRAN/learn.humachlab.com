# Cinematic Web Design Skill

## Intent

Create a reusable, portable skill that helps an agent design and implement distinctive, cinematic websites inspired by supplied references, including GetLayers, 8B, and AnimatedWebs, without reproducing any reference site.

## Goals

- Dynamically inspect free template/theme listings at the time of use and turn suitable results into a concise, ranked set of visual directions for the website being created.
- Translate cinematic traits—editorial composition, strong visual pacing, purposeful motion, atmospheric media, and expressive typography—into original work.
- Inspect the existing project before proposing or changing UI; preserve its routes, content, interactions, architecture, and approved identity unless the user explicitly requests otherwise.
- Treat legibility, responsive behavior, keyboard access, reduced motion, performance, and progressive enhancement as design requirements.
- Make the skill portable: standard `SKILL.md` plus optional Markdown references, with no runtime-specific dependencies.

## Non-goals

- Copying a template's code, images, video, graphics, text, or distinctive page composition.
- Requiring 3D, WebGL, GSAP, video, or any particular framework.
- Replacing the existing site architecture or changing behavior as a side effect of visual work.
- Treating animation intensity as a proxy for cinematic quality.

## Approaches

1. **Reusable reference-led skill (selected).** Use a general workflow that researches references, identifies reusable design principles, maps them to product needs, and implements only approved original adaptations. Keep the three supplied libraries as discoverable starting points, not as the skill's entire scope.
2. **HumachLearn-only skill.** Encode its ink-and-signal identity and current static-site constraints directly. Rejected because it would not transfer cleanly to other sites.
3. **Template imitation skill.** Recreate source templates closely. Rejected because it risks copying protected expression and would overfit the skill to reference sites rather than product needs.

## Constraints and calls

- Install the portable skill directory at `~/.config/opencode/skills/cinematic-web-design/` so OpenCode discovers it globally. Keep the contents in the Agent Skills format so the directory can be copied to another compatible agent runtime.
- Include a reference file containing the three supplied catalog URLs and instructions for dynamically finding currently free, relevant themes. Do not bake in a specific theme, template name, or chosen visual direction. Re-check live availability and free status each time; if a catalog cannot be inspected, say so and keep the shortlist evidence-based.
- Build no changes into HumachLearn as part of creating the skill.
- Test the skill with realistic prompts covering reference research, a cinematic UI implementation request with preservation constraints, and a request that tempts literal template copying. Review the skill outputs qualitatively; don't force subjective design quality into a numerical score.

## Expected behavior

When designing a website, the skill should:

1. Inspect the relevant existing project surface and the current free-theme listings on the three catalog URLs.
2. Report a short, ranked shortlist of currently free themes with direct links, visual traits, product fit, and risks. Do not lock in one theme inside the skill.
3. Propose an original direction and state what it will preserve; ask the user to choose or approve before broad implementation.
4. Implement in the project's existing stack, then verify rendered layouts, core interactions, accessibility, reduced-motion behavior, and obvious performance risks.

## Approval requested

No site redesign or template copying is included. The user approved a reusable, transferable skill and specified that free themes must be discovered dynamically for each future website rather than naming a fixed theme.
