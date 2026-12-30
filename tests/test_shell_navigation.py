from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "assets/css/humachlearn.css").read_text(encoding="utf-8")


class SharedNavigationContractTests(unittest.TestCase):
    def test_shared_header_uses_horizontal_flex_layouts(self):
        self.assertIn(".topbar{display:flex", CSS)
        self.assertIn(".brand{display:flex", CSS)
        self.assertIn(".main-nav{display:flex", CSS)
        self.assertIn(".theme-picker{display:flex", CSS)

    def test_shared_page_shell_is_centered_with_even_gutters(self):
        self.assertRegex(
            CSS,
            r"\.page-shell\{[^}]*margin(?:-inline)?:auto",
        )

    def test_compact_header_search_keeps_a_full_touch_target(self):
        self.assertIn(
            "@media(min-width:681px) and (max-width:900px){.header-search{",
            CSS,
        )
        self.assertIn("min-width:44px", CSS)

    def test_primary_navigation_exposes_the_five_core_destinations(self):
        pages = []
        for page in ROOT.rglob("*.html"):
            if ".superpowers" in page.parts:
                continue
            text = page.read_text(encoding="utf-8", errors="ignore")
            match = re.search(
                r'<nav aria-label="Primary navigation".*?</nav>', text, re.S
            )
            if match:
                pages.append((page, match.group(0)))

        self.assertTrue(pages, "no primary navigation landmarks found")
        failures = []
        for page, nav in pages:
            anchors = re.findall(
                r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', nav, re.S
            )
            labels = [re.sub(r"<.*?>", "", label).strip() for _, label in anchors]
            projects = [
                href for href, label in anchors if label == "Projects"
            ]
            if labels != ["Learn", "Explore", "Reference", "Lab", "Projects"]:
                failures.append(f"{page.relative_to(ROOT)}: {labels}")
            elif len(projects) != 1 or not (
                page.parent / projects[0]
            ).resolve().is_file():
                failures.append(
                    f"{page.relative_to(ROOT)}: invalid Projects target {projects}"
                )

        self.assertFalse(
            failures,
            "primary navigation contract failed:\n" + "\n".join(failures[:20]),
        )

    def test_project_pages_mark_projects_as_the_current_destination(self):
        failures = []
        for page in (ROOT / "projects").glob("*.html"):
            text = page.read_text(encoding="utf-8", errors="ignore")
            nav = re.search(
                r'<nav aria-label="Primary navigation".*?</nav>', text, re.S
            )
            if not nav:
                failures.append(f"{page.relative_to(ROOT)}: missing navigation")
                continue
            current = re.findall(
                r'<a\b([^>]*)aria-current="page"([^>]*)>(.*?)</a>',
                nav.group(0),
                re.S,
            )
            labels = [
                re.sub(r"<.*?>", "", label).strip()
                for _, _, label in current
            ]
            if labels != ["Projects"]:
                failures.append(f"{page.relative_to(ROOT)}: current={labels}")

        self.assertFalse(failures, "\n".join(failures))


if __name__ == "__main__":
    unittest.main()
