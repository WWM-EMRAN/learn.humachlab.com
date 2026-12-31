# Site-wide Preloader Design

## Intent
Give slow HumachLearn page loads a branded, calm loading moment — the Linked H mark drawing itself, the HumachLearn wordmark and tagline, and a thin progress hairline — without flashing on quick loads or trapping the learner on a slow resource.

## Goals
- Applies to every regular page (all `data-academy-version="1"` pages, including 404).
- Uses the Linked H mark, Young Serif / Inter (via existing tokens), and paper/ink/forest/orange palette in light and dark themes.
- Only becomes visible after a page takes longer than 800 ms from navigation start to finish loading.
- Once shown, stays at least 400 ms, then fades out on `window.load`, with a hard 2500 ms safety cutoff.
- Hidden and non-blocking if JavaScript or the preloader script fails.
- Respects `prefers-reduced-motion`: static mark, simple fade.
- Screen-reader status: `role="status"`, `aria-live="polite"`, `aria-label="Loading HumachLearn"`.
- 15 redirect stubs stay untouched because they forward immediately.

## Non-goals
- No change to page content, layout, navigation, SEO metadata, runtime CSS, progress storage or interactions.
- No blocking of page scroll or focus during loading.
- No attempt to cover the browser's blank pre-first-paint wait (impossible from page code).

## Approach
- `assets/css/preloader.css`: fixed full-viewport overlay, bold Linked H tile with SVG stroke-draw loops and crossbar sweep, wordmark/tagline rise, indeterminate hairline; dark theme via existing CSS custom properties; reduced-motion fallback.
- `assets/js/preloader.js`: schedules the show 800 ms from navigation start (using `performance.now()` so slow server responses count); mounts the overlay from an inert `<template>` on demand, so it can show even when the parser is blocked on slow CDN scripts; holds a 400 ms minimum; fades out on `load`; enforces the 2500 ms cap; ignores bfcache restores.
- `scripts/apply-preloader.py`: idempotently injects the head boot block (script, stylesheet and `<template>`) immediately after `<meta charset>` on every regular page with the correct relative prefix and marker comments, so no parser-blocking resource runs before it.
- `docs/preloader-preview.html`: local-only preview page (excluded from published zip) for reviewing animation and themes.
- Tests: `tests/test_preloader.py` checks assets, per-page injection, path resolution, marker state, redirect stubs, reduced motion and timing constants.
- Update `HumachLearn-complete-site.zip` with the new assets and pages.

## Acceptance
- All 1370 regular pages contain exactly one preloader template, one stylesheet link and one early script reference; redirect stubs contain none.
- Existing unit tests, asset checks, QA and accessibility/contrast checks stay green.
- Browser check confirms the overlay appears under throttled load, animates, fades out, never appears on fast loads, and is skipped by reduced-motion styling.
