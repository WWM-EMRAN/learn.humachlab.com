from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
ATLAS_HTML = (ROOT / "explore/atlas.html").read_text(encoding="utf-8")
ATLAS_JS = (ROOT / "assets/js/atlas.js").read_text(encoding="utf-8")


class ExploreContractTests(unittest.TestCase):
    def test_atlas_nodes_are_keyboard_selectable_controls(self):
        self.assertIn('id="atlasSearch"', ATLAS_HTML)
        self.assertIn('id="atlasCategory"', ATLAS_HTML)
        self.assertIn('id="atlasInspector"', ATLAS_HTML)
        self.assertIn('role="button"', ATLAS_JS)
        self.assertIn('tabindex="0"', ATLAS_JS)
        self.assertIn("event.key==='Enter'||event.key===' '", ATLAS_JS)


if __name__ == "__main__":
    unittest.main()
