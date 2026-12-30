from pathlib import Path
import json
import re
import struct
import unittest
import xml.etree.ElementTree as ET
from html import unescape


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://learn.humachlab.com"
OG_IMAGE = f"{SITE}/assets/images/og-cover.png"
SKIP_PARTS = {"node_modules", "docs", ".superpowers", ".git", ".idea"}


def collect_pages():
    regular, stubs = {}, {}
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if any(part in SKIP_PARTS for part in Path(rel).parts):
            continue
        text = path.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in text:
            stubs[rel] = text
        else:
            regular[rel] = text
    return regular, stubs


def canonical_for(rel):
    if rel == "index.html":
        return f"{SITE}/"
    if rel.endswith("/index.html"):
        return f"{SITE}/{rel[:-len('index.html')]}"
    return f"{SITE}/{rel}"


def parse_title(text):
    return unescape(re.search(r"<title[^>]*>(.*?)</title>", text, re.S).group(1)).strip()


def parse_description(text):
    match = re.search(
        r'<meta\b[^>]*\bname="description"[^>]*\bcontent="([^"]*)"', text
    ) or re.search(
        r'<meta\b[^>]*\bcontent="([^"]*)"[^>]*\bname="description"', text
    )
    return unescape(match.group(1)) if match else None


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG: {path}")
    return struct.unpack(">II", data[16:24])


class SeoRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regular, cls.stubs = collect_pages()
        cls.canonicals = {
            rel: canonical_for(rel)
            for rel in cls.regular
            if rel != "404.html"
        }
        cls.valid_urls = set(cls.canonicals.values())

    def test_every_page_has_unique_complete_metadata(self):
        self.assertGreater(len(self.regular), 1300)
        titles = {}
        descriptions = {}
        for rel, text in self.regular.items():
            self.assertEqual(text.count('<html lang="en">'), 1, rel)
            if rel == "404.html":
                continue
            with self.subTest(page=rel):
                self.assertEqual(len(re.findall(r"<title[^>]*>", text)), 1)
                title = parse_title(text)
                self.assertGreaterEqual(len(title), 20)
                self.assertLessEqual(len(title), 65)

                description = parse_description(text)
                self.assertIsNotNone(description)
                self.assertGreaterEqual(len(description), 70)
                self.assertLessEqual(len(description), 165)

                self.assertNotIn(title, titles, f"duplicate title also used by {titles.get(title)}")
                self.assertNotIn(
                    description,
                    descriptions,
                    f"duplicate description also used by {descriptions.get(description)}",
                )
                titles[title] = rel
                descriptions[description] = rel

        self.assertEqual(len(titles), len(self.regular) - 1)
        self.assertEqual(len(descriptions), len(self.regular) - 1)

    def test_head_has_canonical_social_and_structured_data(self):
        for rel, text in self.regular.items():
            if rel == "404.html":
                continue
            with self.subTest(page=rel):
                canonical = self.canonicals[rel]
                canonical_tags = re.findall(
                    r'<link\b[^>]*\brel="canonical"[^>]*>', text
                )
                self.assertEqual(len(canonical_tags), 1)
                self.assertIn(f'href="{canonical}"', canonical_tags[0])

                self.assertEqual(text.count("<!-- seo:start -->"), 1)
                self.assertEqual(text.count("<!-- seo:end -->"), 1)
                self.assertIn(
                    '<meta name="robots" content="index, follow, max-image-preview:large"/>',
                    text,
                )

                title = parse_title(text)
                description = parse_description(text)
                escaped_title = title.replace("&", "&amp;")
                escaped_desc = (
                    description.replace("&", "&amp;")
                    .replace('"', "&quot;")
                    .replace("'", "&#x27;")
                )
                self.assertIn(f'<meta property="og:title" content="{escaped_title}"/>', text)
                self.assertIn(
                    f'<meta property="og:description" content="{escaped_desc}"/>', text
                )
                self.assertIn(f'<meta property="og:url" content="{canonical}"/>', text)
                self.assertIn(f'<meta property="og:image" content="{OG_IMAGE}"/>', text)
                self.assertIn('<meta property="og:image:width" content="1200"/>', text)
                self.assertIn('<meta property="og:image:height" content="630"/>', text)
                self.assertIn('<meta name="twitter:card" content="summary_large_image"/>', text)
                self.assertIn(
                    f'<meta name="twitter:image" content="{OG_IMAGE}"/>', text
                )
                self.assertIn('property="og:site_name" content="HumachLearn"', text)

                self.assertEqual(text.count('<meta name="theme-color"'), 2)
                self.assertIn('<meta name="theme-color" content="#f4f1ea"/>', text)
                self.assertIn(
                    '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#17150f"/>',
                    text,
                )
                self.assertNotIn('content="#4f46e5"', text)

                ld = re.search(
                    r'<script id="seo-structured-data" type="application/ld\+json">(.*?)</script>',
                    text,
                    re.S,
                )
                self.assertIsNotNone(ld)
                data = json.loads(ld.group(1))
                self.assertEqual(data["@context"], "https://schema.org")
                graph = data["@graph"]
                types = {node.get("@type") for node in graph}
                self.assertIn("WebSite", types)
                self.assertIn("EducationalOrganization", types)
                for node in graph:
                    if node.get("@type") == "BreadcrumbList":
                        self.assertGreaterEqual(len(node["itemListElement"]), 2)
                        for item in node["itemListElement"]:
                            self.assertIn(item["item"], self.valid_urls | {canonical})
                if rel != "index.html":
                    main_nodes = [
                        node
                        for node in graph
                        if node.get("@id") in {f"{canonical}#main", f"{canonical}#course"}
                    ]
                    self.assertEqual(len(main_nodes), 1)
                    self.assertEqual(main_nodes[0]["url"], canonical)
                    self.assertIn(
                        main_nodes[0]["@type"],
                        {"Course", "LearningResource", "WebPage"},
                    )

    def test_local_brand_and_social_assets(self):
        for rel, text in self.regular.items():
            with self.subTest(page=rel):
                icon = re.search(r'<link\b[^>]*\brel="icon"[^>]*>', text)
                self.assertIsNotNone(icon)
                icon_href = re.search(r'href="([^"]+)"', icon.group(0)).group(1)
                self.assertIn("humachlearn.svg", icon_href)
                page_dir = (ROOT / rel).parent
                self.assertTrue((page_dir / icon_href).resolve().is_file())

                apple = re.search(r'<link\b[^>]*\brel="apple-touch-icon"[^>]*>', text)
                self.assertIsNotNone(apple)
                self.assertIn('sizes="180x180"', apple.group(0))
                apple_href = re.search(r'href="([^"]+)"', apple.group(0)).group(1)
                self.assertTrue((page_dir / apple_href).resolve().is_file())

        self.assertEqual(png_size(ROOT / "assets/images/og-cover.png"), (1200, 630))
        self.assertEqual(png_size(ROOT / "assets/icons/apple-touch-icon.png"), (180, 180))

    def test_404_and_redirect_stubs_are_noindex(self):
        not_found = self.regular["404.html"]
        self.assertNotIn('rel="canonical"', not_found)
        self.assertEqual(
            re.findall(r'<meta\b[^>]*\bname="robots"[^>]*>', not_found),
            ['<meta name="robots" content="noindex, follow"/>'],
        )

        self.assertEqual(len(self.stubs), 15)
        for rel, text in self.stubs.items():
            with self.subTest(stub=rel):
                self.assertEqual(text.count('<html lang="en">'), 1)
                self.assertEqual(
                    re.findall(r'<meta\b[^>]*\bname="robots"[^>]*>', text),
                    ['<meta name="robots" content="noindex, follow"/>'],
                )
                canonical_tag = re.search(
                    r'<link\b(?=[^>]*\brel="canonical")[^>]*>', text
                )
                self.assertIsNotNone(canonical_tag)
                canonical = re.search(r'href="([^"]+)"', canonical_tag.group(0))
                self.assertIsNotNone(canonical)
                self.assertTrue(canonical.group(1).startswith(SITE + "/"))
                self.assertIn(canonical.group(1), self.valid_urls)
                refresh = re.search(r'content="0; url=([^"]+)"', text)
                self.assertIsNotNone(refresh)
                target = (ROOT / rel).parent / refresh.group(1)
                self.assertTrue(target.is_file())
                self.assertEqual(
                    canonical_for(target.relative_to(ROOT).as_posix()),
                    canonical.group(1),
                )

    def test_sitemap_and_robots_are_complete(self):
        sitemap = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [loc.text for loc in sitemap.findall("sm:url/sm:loc", ns)]
        self.assertEqual(len(locs), len(set(locs)))
        self.assertEqual(set(locs), self.valid_urls)
        self.assertNotIn(f"{SITE}/404.html", locs)
        for rel in self.stubs:
            self.assertNotIn(canonical_for(rel), locs)
        self.assertEqual(locs[0], f"{SITE}/")

        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn(f"Sitemap: {SITE}/sitemap.xml", robots)

    def test_every_image_has_alt_dimensions_and_local_source(self):
        total = 0
        for rel, text in self.regular.items():
            page_dir = (ROOT / rel).parent
            for match in re.finditer(r"<img\b[^>]*>", text):
                total += 1
                tag = match.group(0)
                with self.subTest(page=rel, tag=tag[:90]):
                    alt = re.search(r'\balt="([^"]*)"', tag)
                    self.assertIsNotNone(alt)
                    self.assertTrue(alt.group(1).strip())
                    width = re.search(r'\bwidth="([0-9]+)"', tag)
                    height = re.search(r'\bheight="([0-9]+)"', tag)
                    self.assertIsNotNone(width)
                    self.assertIsNotNone(height)
                    self.assertGreater(int(width.group(1)), 0)
                    self.assertGreater(int(height.group(1)), 0)
                    src = re.search(r'\bsrc="([^"]+)"', tag)
                    self.assertIsNotNone(src)
                    if not re.match(r"^(https?:)?//|^data:", src.group(1)):
                        asset = (page_dir / src.group(1).split("?")[0]).resolve()
                        self.assertTrue(asset.is_file(), asset)
        self.assertGreater(total, 200)

    def test_sitewide_css_runtime_replaces_tailwind_cdn(self):
        runtime = ROOT / "assets/css/runtime.css"
        self.assertTrue(runtime.is_file())
        css = runtime.read_text(encoding="utf-8")
        for selector in (
            ".mt-4",
            ".mt-6",
            ".mt-7",
            ".mt-8",
            ".grid",
            ".gap-6",
            ".lg\\:grid-cols-2",
        ):
            self.assertIn(selector, css)
        self.assertGreater(len(css), 4000)

        linked = 0
        for rel, text in self.regular.items():
            with self.subTest(page=rel):
                self.assertNotIn("@tailwindcss", text)
                self.assertNotIn("cdn.jsdelivr.net", text)
                if 'href="' in text and "assets/css/runtime.css" in text:
                    linked += 1
                    self.assertLess(
                        text.find("assets/css/runtime.css"),
                        text.find("assets/css/humachlearn.css"),
                    )
                else:
                    self.assertRegex(rel, r"__section-\d+-test\.html$")
        self.assertEqual(linked, 1318)
        self.assertEqual(len(self.regular) - linked, 52)
        for rel, text in self.stubs.items():
            self.assertNotIn("@tailwindcss", text)

    def test_single_linked_h_brand_theme_and_no_legacy_artifacts(self):
        forbidden = (
            "academy-graduation-handshake",
            "Graduation Handshake",
            "graduation-handshake",
            "M4.6 17.2 17.4 11.6l12.8 5.6-12.8 5.6z",
            "M31.6 15.4 45.2 9.6l13.6 5.8L45.2 21.2z",
            "M4 20 17 4",
            "academy-bridge-h",
            "Bridge H",
            "M32 5 56.5 14.4",
            "M20.4 19.3",
            "M18.8 47.4",
            'content="#4f46e5"',
        )
        for rel, text in {**self.regular, **self.stubs}.items():
            for needle in forbidden:
                with self.subTest(page=rel, needle=needle):
                    self.assertNotIn(needle, text)
        for rel, text in self.regular.items():
            with self.subTest(page=rel, needle="linked-h mark"):
                self.assertIn(
                    'x="19.5" y="28.2" width="25" height="7.6" rx="3.8"', text
                )

        config = (ROOT / "config/site-config.js").read_text(encoding="utf-8")
        loader = (ROOT / "assets/js/logo-loader.js").read_text(encoding="utf-8")
        brand = (ROOT / "resources/brand-system.html").read_text(encoding="utf-8")
        self.assertIn("academy-linked-h", config)
        self.assertIn("academy-linked-h", loader)
        self.assertIn("academy-linked-h", brand)
        self.assertIn("Linked H", brand)
        for rel in self.regular:
            text = self.regular[rel]
            if rel == "404.html":
                continue
            self.assertIn("HumachLearn Linked H mark on paper", text, rel)

if __name__ == "__main__":
    unittest.main()
