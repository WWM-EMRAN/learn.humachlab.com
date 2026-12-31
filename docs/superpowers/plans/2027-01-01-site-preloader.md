# Site-wide Preloader Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a branded Linked H preloader to every regular HumachLearn page that appears only for slow loads and fades out reliably.

**Architecture:** One shared CSS file and one shared JS file handle presentation and timing. A Python script injects a marked head boot block (script, stylesheet and inert `<template>`) right after `<meta charset>` in each regular page with the right relative paths; the script mounts the overlay on demand so slow parser-blocking CDN scripts cannot delay it. Redirect stubs are skipped.

**Tech Stack:** Static HTML, CSS, vanilla JS, Python injection script, unittest, Playwright verification.

**Spec:** `docs/superpowers/specs/2027-01-01-site-preloader-design.md`

## Global Constraints
- Delay 800 ms from navigation start before showing; minimum visible 400 ms; hard cap 2500 ms.
- Respect `prefers-reduced-motion`; no focus trap; no scroll lock; no changes to existing content, SEO or runtime CSS.
- Use Linked H mark and existing CSS tokens (`--paper`, `--charcoal`, `--muted`, `--line`, `--orange`).
- Exclude `docs/`, `node_modules/`, tests, scripts and the 15 redirect stubs from the published zip.

## Review Focus
- Fast local page loads never flash the overlay.
- Slow loads show the overlay and still fade out by 2500 ms even if `load` never fires.
- No-JS and preloader-script failure leave content readable with no stuck overlay.
- bfcache restores never leave the overlay visible.
- Every relative asset path resolves from its page depth.

## Task 1: Static contract tests
- [x] Create `tests/test_preloader.py` asserting assets, timing constants, per-page injection, resolved paths, markers and stub exclusion.
- [x] Run `python -X utf8 -m unittest tests.test_preloader -v` and confirm failure.

## Task 2: Implement assets
- [x] Create `assets/css/preloader.css` and `assets/js/preloader.js`.
- [x] Run the unit test; asset assertions pass.

## Task 3: Inject into all regular pages
- [x] Create `scripts/apply-preloader.py` and run it.
- [x] Re-run unit tests; per-page assertions pass.

## Task 4: Verify and package
- [x] Run full unittest suite, `npm run assets:check`, Playwright slow/fast/reduced-motion checks.
- [x] Create `docs/preloader-preview.html`, rebuild `HumachLearn-complete-site.zip`, refresh local browser preview.
