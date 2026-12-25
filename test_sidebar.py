import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

OVERRIDE = Path(__file__).parent / "overrides" / "toc.html"


class AnchorParser(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.feed(body)

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        attrs = dict(attrs)
        if {"reference", "internal"} <= set(attrs.get("class", "").split()):
            self.links.append(attrs.get("href"))


class Sidebar(unittest.TestCase):
    def build(self, *, override=True, depth=5, titles_only=False, collapsed=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs/index.md").write_text("# Home\n", encoding="utf-8")
            (root / "docs/guide.md").write_text(
                "Title: Page title\n\n"
                "# First section\n\n## A child\n\n### A leaf\n\n"
                "# Second section\n\n## Another child\n",
                encoding="utf-8",
            )
            if override:
                (root / "overrides").mkdir()
                shutil.copyfile(OVERRIDE, root / "overrides/toc.html")
            custom = "  custom_dir: overrides\n" if override else ""
            (root / "mkdocs.yml").write_text(
                "site_name: Test\nnav:\n  - Home: index.md\n  - Guide: guide.md\n"
                "theme:\n  name: readthedocs\n" + custom
                + f"  navigation_depth: {depth}\n"
                + f"  titles_only: {str(titles_only).lower()}\n"
                + f"  collapse_navigation: {str(collapsed).lower()}\n",
                encoding="utf-8",
            )
            subprocess.run(
                [sys.executable, "-m", "mkdocs", "build", "--strict"],
                cwd=root, check=True, capture_output=True, text=True, timeout=30,
            )
            return tuple(
                AnchorParser((root / file).read_text(encoding="utf-8")).links
                for file in ("site/guide/index.html", "site/index.html")
            )

    def test_stock_rtd_reproduces_missing_sections(self):
        active, _ = self.build(override=False)
        self.assertIn("#a-child", active)
        self.assertNotIn("#first-section", active)
        self.assertNotIn("#second-section", active)
        self.assertNotIn("#another-child", active)

    def test_includes_both_roots_and_descendants_in_order(self):
        active, _ = self.build()
        expected = ["#first-section", "#a-child", "#a-leaf", "#second-section", "#another-child"]
        self.assertEqual([x for x in active if x in expected], expected)

    def test_other_pages_use_page_path_and_fragment(self):
        _, home = self.build()
        self.assertIn("guide/#second-section", home)

    def test_follows_depth_limit(self):
        active, _ = self.build(depth=2)
        self.assertIn("#second-section", active)
        self.assertNotIn("#another-child", active)

    def test_preserves_titles_only(self):
        active, _ = self.build(titles_only=True)
        self.assertNotIn("#first-section", active)

    def test_preserves_collapse_navigation(self):
        active, home = self.build(collapsed=True)
        self.assertIn("#second-section", active)
        self.assertNotIn("guide/#second-section", home)


if __name__ == "__main__":
    unittest.main()
