from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CSS_PATH = ROOT / "assets/css/preloader.css"
JS_PATH = ROOT / "assets/js/preloader.js"
SKIP_PARTS = {"node_modules", "docs", ".superpowers", ".git", ".idea"}


def collect_pages():
    regular, stubs = [], []
    for path in sorted(ROOT.rglob("*.html")):
        if any(part in SKIP_PARTS for part in path.relative_to(ROOT).parts):
            continue
        text = path.read_text(encoding="utf-8")
        if 'data-academy-version="1"' in text:
            regular.append((path, text))
        elif 'http-equiv="refresh"' in text or "location.replace" in text:
            stubs.append((path, text))
    return regular, stubs


class SitePreloaderContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.is_file() else ""
        cls.js = JS_PATH.read_text(encoding="utf-8") if JS_PATH.is_file() else ""
        cls.regular, cls.stubs = collect_pages()

    def test_preloader_assets_render_linked_h_brand_and_motion(self):
        self.assertTrue(self.css, "assets/css/preloader.css is missing")
        self.assertTrue(self.js, "assets/js/preloader.js is missing")
        for token in (
            ".hl-preloader{",
            ".hl-preloader.is-visible{",
            "@keyframes hl-pre-frame{",
            "@keyframes hl-pre-draw{",
            "@keyframes hl-pre-link{",
            "@keyframes hl-pre-slide{",
            "prefers-reduced-motion: reduce",
            "animation:none",
            "var(--paper",
            "var(--orange",
        ):
            self.assertIn(token, self.css)
        for token in (
            "const DELAY = 800;",
            "Math.max(0, DELAY - now())",
            "const MIN_VISIBLE = 400;",
            "const MAX_WAIT = 2500;",
            "hl-preloader-template",
            "data-hl-preloader",
            "window.addEventListener('load'",
            "pageshow",
            "aria-hidden",
            "is-visible",
            "is-leaving",
            "document.body || document.documentElement",
        ):
            self.assertIn(token, self.js)

    def test_every_regular_page_has_one_working_preloader(self):
        self.assertGreater(len(self.regular), 1300)
        for path, text in self.regular:
            rel = path.relative_to(ROOT).as_posix()
            with self.subTest(page=rel):
                self.assertEqual(text.count("data-hl-preloader"), 1)
                self.assertEqual(text.count('class="hl-preloader"'), 1)
                self.assertEqual(text.count("hl-preloader:head:start"), 1)
                self.assertEqual(text.count("hl-preloader:body:start"), 0)
                self.assertEqual(text.count('id="hl-preloader-template"'), 1)
                self.assertRegex(
                    text,
                    r'<template id="hl-preloader-template">'
                    r'<div class="hl-preloader" data-hl-preloader',
                )
                css_link = re.search(
                    r'<link\b[^>]*href="([^"]*assets/css/preloader\.css)"', text
                )
                js_src = re.search(
                    r'<script\b[^>]*src="([^"]*assets/js/preloader\.js)"', text
                )
                self.assertIsNotNone(css_link, "preloader stylesheet is not linked")
                self.assertIsNotNone(js_src, "preloader script is not linked")
                self.assertTrue((path.parent / css_link.group(1)).resolve().is_file())
                self.assertTrue((path.parent / js_src.group(1)).resolve().is_file())
                head_end = text.index("</head>")
                self.assertLess(text.index("assets/js/preloader.js"), head_end)
                self.assertLess(text.index('id="hl-preloader-template"'), head_end)
                self.assertLess(text.index("hl-preloader:head:end"), head_end)
                # The boot script must run before parser-blocking CDN scripts
                # and before the render-blocking local stylesheets.
                script_at = text.index("assets/js/preloader.js")
                if "assets/css/runtime.css" in text:
                    self.assertLess(script_at, text.index("assets/css/runtime.css"))
                for cdn in ("https://cdn.plot.ly", "cdnjs.cloudflare.com"):
                    if cdn in text:
                        self.assertLess(script_at, text.index(cdn))
                self.assertIn('role="status"', text)
                self.assertIn('aria-live="polite"', text)
                self.assertIn('aria-label="Loading HumachLearn"', text)
                self.assertIn("Understand how data thinks.", text)
                self.assertIn('pathLength="100"', text)
                self.assertIn('x="19.5" y="28.2" width="25" height="7.6" rx="3.8"', text)

    def test_redirect_stubs_do_not_paint_a_preloader(self):
        self.assertEqual(len(self.stubs), 15)
        for path, text in self.stubs:
            with self.subTest(page=path.relative_to(ROOT).as_posix()):
                self.assertNotIn("data-hl-preloader", text)
                self.assertNotIn("preloader.css", text)
                self.assertNotIn("preloader.js", text)


if __name__ == "__main__":
    unittest.main()
