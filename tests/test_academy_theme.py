from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "assets/css/academy.css").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
CONFIG = (ROOT / "config/site-config.js").read_text(encoding="utf-8")
LOGO_LOADER = (ROOT / "assets/js/logo-loader.js").read_text(encoding="utf-8")
SKIP_PARTS = {"node_modules", "docs", ".superpowers", ".git"}


def html_pages():
    for path in sorted(ROOT.rglob("*.html")):
        if any(part in SKIP_PARTS for part in path.relative_to(ROOT).parts):
            continue
        text = path.read_text(encoding="utf-8")
        if 'data-academy-version="1"' in text:
            yield path, text


def main_image_sources(text):
    main = re.search(r"<main\b[\s\S]*?</main>", text)
    if not main:
        return []
    return re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', main.group(0))


class AcademyThemeRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = list(html_pages())

    def test_every_migrated_page_uses_one_stable_brand_mark(self):
        self.assertGreater(len(self.pages), 1000)
        for path, text in self.pages:
            rel = path.relative_to(ROOT).as_posix()
            with self.subTest(page=rel):
                self.assertRegex(text, r'<link[^>]+humachlearn\.svg[^>]*rel="icon"|<link[^>]+rel="icon"[^>]+humachlearn\.svg')
                self.assertNotIn("assets/logos/", text)
                self.assertNotIn('class="brand-mark"', text)
                self.assertNotIn("academy-footer-word", text)
                header = re.search(r"<header\b[\s\S]*?</header>", text)
                self.assertIsNotNone(header)
                self.assertIn('class="academy-mark"', header.group(0))
                self.assertIn("<svg", header.group(0))
                footer = re.search(r"<footer\b[\s\S]*?</footer>", text)
                self.assertIsNotNone(footer)
                self.assertIn('class="academy-mark"', footer.group(0))
                self.assertNotIn("<img", footer.group(0))
        self.assertIn('"mode": "fixed"', CONFIG)
        self.assertIn('"fixed": "academy-linked-h"', CONFIG)
        self.assertNotIn("academy-pencil", CONFIG)
        self.assertNotIn("academy-graduation-handshake", CONFIG)
        self.assertNotIn("academy-bridge-h", CONFIG)
        self.assertNotIn("Math.random", LOGO_LOADER)
        self.assertIn("academy-linked-h", LOGO_LOADER)
        self.assertNotIn("academy-bridge-h", LOGO_LOADER)
        self.assertNotIn("academy-graduation-handshake", LOGO_LOADER)

    def test_linked_h_mark_is_the_only_logo_and_favicon(self):
        svg = (ROOT / "assets/icons/humachlearn.svg").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 64 64"', svg)
        self.assertIn('role="img"', svg)
        self.assertIn('aria-label="HumachLearn"', svg)
        # Linked H: two upright loops (ink human, forest machine) joined by an orange learning link.
        self.assertIn('x="11.5" y="12.5" width="15" height="39" rx="7.5"', svg)
        self.assertIn('stroke="#1e3a32" stroke-width="5.6"', svg)
        self.assertIn('x="19.5" y="28.2" width="25" height="7.6" rx="3.8"', svg)
        self.assertIn('fill="#f0532b" stroke="#f4f1ea" stroke-width="2.4"', svg)
        # Retired Bridge H, pencil and graduation-handshake marks are gone everywhere.
        self.assertNotIn("M32 5 56.5 14.4", svg)
        self.assertNotIn("M20.4 19.3", svg)
        self.assertNotIn("M18.8 47.4", svg)
        self.assertNotIn("M4 20 17 4", svg)
        self.assertNotIn("M4.6 17.2 17.4 11.6l12.8 5.6-12.8 5.6z", svg)
        self.assertNotIn("M31.6 15.4 45.2 9.6l13.6 5.8L45.2 21.2z", svg)
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        header = re.search(r"<header\b[\s\S]*?</header>", home).group(0)
        self.assertIn('x="19.5" y="28.2" width="25" height="7.6" rx="3.8"', header)
        self.assertIn('stroke="#1e3a32" stroke-width="5.6"', header)
        self.assertNotIn("M32 5 56.5 14.4", home)
        self.assertNotIn("M18.8 47.4", home)
        self.assertNotIn("M4 20 17 4", home)
        self.assertNotIn("M4.6 17.2", home)
        for path, text in self.pages:
            with self.subTest(page=path.relative_to(ROOT).as_posix()):
                self.assertIn('x="19.5" y="28.2" width="25" height="7.6" rx="3.8"', text)
                self.assertNotIn("M32 5 56.5 14.4", text)
                self.assertNotIn("academy-bridge-h", text)
                self.assertNotIn("academy-graduation-handshake", text)
                self.assertNotIn("M4.6 17.2 17.4 11.6l12.8 5.6-12.8 5.6z", text)

    def test_card_lists_use_distinct_local_photos(self):
        expected = {
            "index.html": 15,
            "explore/experiences/index.html": 37,
            "explore/index.html": 13,
            "projects/index.html": 12,
            "learn/index.html": 4,
            "courses/index.html": 4,
        }
        for rel, count in expected.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            srcs = main_image_sources(text)
            with self.subTest(page=rel):
                self.assertEqual(len(srcs), count)
                self.assertEqual(len(srcs), len(set(srcs)), "photo reused within one page")
                for src in srcs:
                    self.assertIn("assets/images/academy/", src)
                    self.assertTrue((ROOT / rel.rsplit("/", 1)[0] / src).resolve().is_file() if "/" in rel else (ROOT / src).is_file())

    def test_every_project_case_study_shows_its_own_photo(self):
        pages = sorted((ROOT / "projects").glob("humach-*.html"))
        self.assertEqual(len(pages), 12)
        for page in pages:
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                match = re.search(r'<img class="academy-detail-image project-detail-image" src="([^"]+)"', text)
                self.assertIsNotNone(match)
                self.assertTrue((page.parent / match.group(1)).resolve().is_file())

    def test_hero_has_no_stamp_and_shows_stored_lesson_progress(self):
        self.assertNotIn("academy-reveal-stamp", HOME)
        self.assertNotIn("Photograph revealed", HOME)
        self.assertIn("Your progress", HOME)
        self.assertIn("data-hero-progress", HOME)
        self.assertIn('role="progressbar"', HOME)
        self.assertIn("data-hero-progress-note", HOME)
        self.assertNotIn(".academy-reveal-stamp", CSS)
        self.assertIn(".academy-progress-note{", CSS)
        for path, text in self.pages:
            if path == ROOT / "index.html":
                continue
            self.assertNotIn("academy-reveal-stamp", text, path.as_posix())
        script = (ROOT / "assets/js/academy.js").read_text(encoding="utf-8")
        self.assertIn("humachlearn-course-progress", script)
        self.assertIn("localStorage.getItem(PROGRESS_KEY)", script)
        for prefix in ("python-programming__", "data-analytics__", "data-science__", "machine-learning__"):
            self.assertIn(prefix, script)
        self.assertNotIn("academy-reveal-stamp", script)

    def test_hero_subject_buttons_use_full_path_names(self):
        self.assertIn('data-hero-subject="analytics" aria-pressed="false">Data Analytics</button>', HOME)
        self.assertIn('data-hero-subject="science" aria-pressed="false">Data Science</button>', HOME)
        self.assertNotIn(">Analytics</button>", HOME)
        self.assertNotIn(">Science</button>", HOME)

    def test_brand_system_page_documents_the_single_linked_h_mark(self):
        page = (ROOT / "resources/brand-system.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('class="logo-tile"'), 1)
        self.assertIn("../assets/icons/humachlearn.svg", page)
        self.assertIn("Linked H", page)
        self.assertIn("two interlocking loops", page)
        self.assertIn('mode: "fixed"', page)
        self.assertIn('fixed: "academy-linked-h"', page)
        self.assertNotIn("Bridge H", page)
        self.assertNotIn("academy-bridge-h", page)
        self.assertNotIn("Graduation Handshake", page)
        self.assertNotIn("graduation-handshake", page)
        self.assertNotIn("academy-graduation-handshake", page)
        self.assertNotIn("orange pencil", page)
        self.assertNotIn("academy-pencil", page)
        self.assertNotIn("open-book.svg", page)
        self.assertNotIn("Ten learning-inspired", page)

    def test_academy_stylesheet_keeps_search_field_padding_and_clean_back_to_top(self):
        self.assertIn(".search-panel .search-input{padding:0 14px", CSS)
        self.assertIn(".experience-search input{padding:14px 18px}", CSS)
        self.assertIn(".back-progress:after{display:none}", CSS)
        self.assertIn(".back-arrow{position:relative;z-index:1;display:block;width:18px;height:18px", CSS)
        self.assertIn(".back-to-top{background:#17150f;color:#f4f1ea", CSS)


if __name__ == "__main__":
    unittest.main()
