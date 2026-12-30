from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
LEARN = (ROOT / "learn/index.html").read_text(encoding="utf-8")


class LearnDirectoryContractTests(unittest.TestCase):
    def test_curated_paths_are_a_semantic_list_of_choices(self):
        match = re.search(
            r'<ul class="learn-pathway-list".*?</ul>', LEARN, re.S
        )
        self.assertIsNotNone(match, "curated paths should be a semantic list")
        paths = re.findall(r'<li\b[^>]*>\s*<a\b[^>]*href="([^"]+)"', match.group(0))
        self.assertEqual(
            set(paths),
            {
                "python.html",
                "data-analytics.html",
                "data-science.html",
                "machine-learning.html",
            },
        )
        self.assertEqual(len(paths), 4)

    def test_each_path_retains_module_and_deep_lesson_counts(self):
        self.assertEqual(LEARN.count('class="mode-meta"'), 4)
        self.assertEqual(LEARN.count('class="mode-card pathway-mode"'), 4)
        self.assertIn("The full curriculum remains available", LEARN)


if __name__ == "__main__":
    unittest.main()
