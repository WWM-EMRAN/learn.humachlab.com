# Online Course redesign — 28 December 2026

## Selected direction
The user explicitly requested the same theme, colors and layout as SoloFoundry's
Online Course template, across the entire HumachLearn website. This supersedes
the earlier ink-and-signal visual direction. This is a static implementation of
the selected design, not an import of Framer's runtime or CMS.

Reference: https://www.framer.com/marketplace/templates/online-course/
Live demo: https://nuanced-screenshot-385541.framer.app/
Inspected: homepage, course catalog, course detail and about page.

## Visual contract
- Young Serif headings, Inter body, Fragment Mono labels, self-hosted.
- Paper #F4F1EA, ink #17150F, orange #F0532B, forest #1E3A32.
- Floating pill navigation; black action with inset orange arrow.
- Full-bleed photographic hero; large left headline on desktop, photo first on
  mobile; bottom-right floating course card, sketch-to-color interaction.
- Numbered section labels, spacious editorial headings, paper course cards with
  large images and fine rules, forest course showcase, orange closing section.
- Course catalogs: title and summary, subject filters, photographed course grid.
- Course detail: editorial title, image, outcomes and syllabus; sticky learning
  navigation. Technical lessons keep their real controls and readable layout.
- Dark theme extends the same ink/paper hierarchy.

## Content and interaction
Keep routes, learning text, search, progress storage, quizzes, labs and diagrams.
Move the homepage atlas into the exploration section. Use actual course metadata;
no fictional students, testimonials, pricing or completion statistics.
Sketch completion is explicitly image-reveal progress, never learner mastery.
Provide touch and keyboard reveal controls and reduced-motion behavior.

## Implementation and verification
1. Back up existing HTML/CSS before migration.
2. Fetch self-hosted fonts and replaceable photography. Requested generation was
   attempted but failed because the connected image account has no credits.
3. Add an authoritative shared academy stylesheet and interaction module.
4. Rebuild homepage and catalog layouts; apply the shared system and image
   treatments to all existing page families through an idempotent migration.
5. Check content/route/control preservation, browser layouts and core actions.

Design attribution belongs to SoloFoundry's Online Course template. Framer's
Limited Commercial License permits use/modification in an end project; this work
is a HumachLearn site, not a redistributed standalone template.
