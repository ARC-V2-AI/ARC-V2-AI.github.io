from __future__ import annotations

import unittest
from html.parser import HTMLParser
from pathlib import Path


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.hrefs: list[str] = []
        self.title_text = ""
        self.in_title = False
        self.h1_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if values.get("href"):
            self.hrefs.append(values["href"])
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1_count += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data


class ProjectSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = Path(__file__).resolve().parents[1] / "index.html"
        cls.source = cls.html.read_text(encoding="utf-8")
        cls.parser = SiteParser()
        cls.parser.feed(cls.source)

    def test_page_has_title_and_single_primary_heading(self) -> None:
        self.assertIn("ARC V2", self.parser.title_text)
        self.assertEqual(self.parser.h1_count, 1)

    def test_all_internal_fragment_links_have_targets(self) -> None:
        missing = [
            href for href in self.parser.hrefs
            if href.startswith("#") and href[1:] not in self.parser.ids
        ]
        self.assertEqual(missing, [], f"Broken local fragment links: {missing}")

    def test_all_current_arc_repositories_are_linked(self) -> None:
        repositories = [
            "core",
            "service-runner",
            "inference-runtime",
            "inference-client",
            "memory",
            "registry",
            "installer",
            "util",
            "ARC-V2-Docs",
        ]
        for name in repositories:
            self.assertIn(f"https://github.com/ARC-V2-AI/{name}", self.source)

    def test_published_docs_and_installer_are_present(self) -> None:
        self.assertIn("https://arc-v2-ai.github.io/ARC-V2-Docs/", self.source)
        self.assertIn("https://raw.githubusercontent.com/ARC-V2-AI/installer/main/install.sh", self.source)
        self.assertNotIn("guided installer is on my list", self.source)


if __name__ == "__main__":
    unittest.main()
