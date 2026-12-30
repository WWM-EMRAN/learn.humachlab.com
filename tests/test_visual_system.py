from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "assets/css/humachlearn.css").read_text(encoding="utf-8")
ATLAS_JS = (ROOT / "assets/js/atlas.js").read_text(encoding="utf-8")
SITE_JS = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")


class VisualSystemContractTests(unittest.TestCase):
    def test_light_and_dark_themes_define_the_shared_visual_tokens(self):
        for theme in ("light", "dark"):
            matches = re.findall(
                rf":root\[data-theme={theme}\]\s*\{{([^}}]+)\}}", CSS
            )
            self.assertTrue(matches, f"missing {theme} theme tokens")
            for token in (
                "--surface-canvas",
                "--surface-panel",
                "--ink",
                "--blue",
                "--cyan",
                "--amber",
            ):
                self.assertTrue(
                    any(token in block for block in matches),
                    f"{theme} is missing {token}",
                )

    def test_graph_edges_are_marked_for_explanatory_motion(self):
        self.assertIn('class="atlas-preview-lines"', ATLAS_JS)
        self.assertIn(".atlas-preview-lines line", CSS)
        arrival = re.search(r"@keyframes atlasArrive\s*\{([^}]+)\}", CSS)
        self.assertIsNotNone(arrival)
        self.assertNotIn("transform", arrival.group(1))
        reduced = CSS.rsplit("@media(prefers-reduced-motion:reduce)", 1)[-1]
        self.assertNotIn(".atlas-preview-node{opacity:1;transform:none}", reduced)

    def test_redesigned_motion_has_a_reduced_motion_path(self):
        self.assertRegex(CSS, r"@media\s*\(prefers-reduced-motion:\s*reduce\)")
        self.assertIn(".atlas-preview-node", CSS)

    def test_reading_content_is_not_hidden_for_scroll_reveals(self):
        self.assertNotIn("reveal-ready", SITE_JS)
        reveal_rules = re.findall(r"\.reveal-ready\s*\{([^}]+)\}", CSS)
        self.assertTrue(reveal_rules)
        self.assertNotIn("opacity:0", reveal_rules[-1].replace(" ", ""))

    def test_blueprint_visual_identity_has_distinct_palette_and_chapter_markers(self):
        light = "\n".join(re.findall(r":root\[data-theme=light\]\s*\{([^}]+)\}", CSS))
        dark = "\n".join(re.findall(r":root\[data-theme=dark\]\s*\{([^}]+)\}", CSS))
        self.assertIn("--blue:#2544d8", light)
        self.assertIn("--cyan:#0098b7", light)
        self.assertIn("--amber:#be4a2b", light)
        self.assertIn("--bg:#0a1426", dark)
        self.assertIn(".path-module-number{", CSS)
        self.assertIn("background:var(--blue);color:#fff", CSS)

    def test_learning_paths_and_lessons_have_a_modern_navigation_rail(self):
        self.assertIn(".path-guide>.path-rail", CSS)
        self.assertIn(".lesson-layout>.lesson-sidebar", CSS)
        self.assertIn("background:#0d1b2e", CSS)
        self.assertRegex(CSS, r"@media\s*\(max-width:\s*680px\)[^{]*\{[^}]*\.path-guide")

    def test_approved_sitewide_signal_palette_has_shared_tokens(self):
        for token in (
            "--surface-ink:#0b1626",
            "--surface-ink-raised:#14243a",
            "--signal-cobalt:#5b7cff",
            "--signal-teal:#52ddca",
            "--signal-coral:#ef805d",
        ):
            self.assertIn(token, CSS)

    def test_homepage_keeps_atlas_and_learning_sequence_below_the_image_hero(self):
        self.assertIn('data-academy-hero', HOME)
        self.assertIn('class="atlas-feature"', HOME)
        self.assertIn('class="academy-route"', HOME)
        self.assertLess(HOME.index('data-academy-hero'), HOME.index('id="miniAtlas"'))

    def test_page_heroes_keep_blanket_grids_and_ambient_orbits_off(self):
        heroes = re.findall(r"\.mode-hero\{([^}]+)\}", CSS)
        self.assertTrue(heroes)
        for hero in heroes:
            self.assertNotIn("--science-grid", hero)
            self.assertNotIn("--field-grid", hero)
        self.assertRegex(CSS, r"\.mode-hero:before\{display:none")
        self.assertIn(".atlas-canvas{", CSS)

    def test_mobile_navigation_has_landmark_control_and_keyboard_focus_return(self):
        self.assertIn("aria-controls", SITE_JS)
        self.assertIn("Mobile primary navigation", SITE_JS)
        self.assertIn("panel.querySelector('a')?.focus()", SITE_JS)
        self.assertIn("toggle.focus()", SITE_JS)

    def test_recursive_font_is_served_from_the_site(self):
        self.assertIn('font-family:"Recursive"', CSS)
        self.assertIn("../fonts/recursive-latin-wght-normal.woff2", CSS)
        self.assertIn('body{font-family:"Recursive"', CSS)
        self.assertTrue(
            (ROOT / "assets/fonts/recursive-latin-wght-normal.woff2").is_file()
        )
        self.assertIn('font-family:"Recursive Mono"', CSS)
        self.assertIn('code,kbd,samp,.code-wrap pre,.lab-terminal{font-family:"Recursive Mono"', CSS)
        self.assertTrue(
            (ROOT / "assets/fonts/recursive-latin-mono-normal.woff2").is_file()
        )

    def test_active_page_families_have_purpose_specific_shared_treatments(self):
        for selector in (
            ".explore-hero .explore-mini-atlas",
            ".reference-hero .reference-stack",
            ".lab-hero .hero-actions",
            ".project-grid.expanded .project-card.rich",
            ".directory-hero+.search-panel",
        ):
            self.assertIn(selector, CSS)

    def test_course_redesign_has_progressive_visuals_and_reduced_motion(self):
        for selector in (
            ".home-route:before",
            ".home-route-step",
            ".home-entry-primary",
            ".learn-pathway-list .pathway-mode",
            ".course-module",
            ".course-lesson-link",
        ):
            self.assertIn(selector, CSS)
        self.assertIn("--course-marker:", CSS)
        reduced = CSS.rsplit("@media(prefers-reduced-motion:reduce)", 1)[-1]
        self.assertIn(".home-route a", reduced)

    def test_course_redesign_keeps_existing_light_and_dark_theme_tokens(self):
        for theme in ("light", "dark"):
            self.assertRegex(
                CSS,
                rf":root\[data-theme={theme}\]\s*\{{[^}}]*--course-paper:",
            )
        self.assertIn("font-family:Georgia,\"Times New Roman\",serif", CSS)
        self.assertIn("--course-marker:#f15b3c", CSS)
        self.assertIn("content:\"START HERE\"", CSS)
        self.assertIn("border:1px dashed var(--course-marker)", CSS)


if __name__ == "__main__":
    unittest.main()
