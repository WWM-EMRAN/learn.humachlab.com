from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "index.html").read_text(encoding="utf-8")


class HomepageContractTests(unittest.TestCase):
    def test_homepage_exposes_the_three_primary_learning_jobs(self):
        self.assertIn('data-home-action="choose"', HOME)
        self.assertIn('data-home-action="find"', HOME)
        self.assertIn('data-home-action="practice"', HOME)
        self.assertIn('data-home-action="apply"', HOME)

    def test_homepage_keeps_the_atlas_as_a_real_svg_preview(self):
        self.assertIn('id="miniAtlas"', HOME)
        self.assertIn('href="explore/atlas.html"', HOME)

    def test_homepage_has_a_progressive_resume_slot(self):
        self.assertIn('data-home-resume', HOME)
        self.assertIn('assets/js/homepage.js', HOME)

    def test_primary_navigation_includes_projects(self):
        primary_nav = HOME.split('<nav aria-label="Primary navigation"', 1)[1].split("</nav>", 1)[0]
        self.assertIn('href="projects/index.html"', primary_nav)

    def test_hero_copy_keeps_the_connected_learning_promise_readable(self):
        self.assertIn("machine learning&mdash;connected", HOME)

    def test_homepage_explains_learning_as_a_sequence_not_four_equal_modes(self):
        self.assertIn('class="academy-route"', HOME)
        self.assertNotIn('class="mode-card-grid"', HOME)

    def test_homepage_uses_headings_without_kicker_labels(self):
        self.assertNotIn('class="eyebrow"', HOME)


if __name__ == "__main__":
    unittest.main()
