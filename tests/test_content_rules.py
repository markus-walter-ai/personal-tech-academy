from pathlib import Path
import tempfile
import unittest

from scripts.check_content_rules import check, teaching_pages

ROOT = Path(__file__).resolve().parents[1]
SOURCES = "\n## Sources\n\nChecked 2026-12-27.\n\n- [Docs](https://example.org/)\n"


class ContentRulesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.docs = Path(self.temp.name).resolve() / "docs"
        (self.docs / "free").mkdir(parents=True)
        (self.docs / "free/topic.yml").write_text("reader_question: Why?\navailable_levels: []\n", encoding="utf-8")

    def page(self, text, name="free/index.md"):
        path = self.docs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return "\n".join(check(self.docs))

    def test_repository_follows_the_must_rules(self):
        self.assertGreater(len(teaching_pages(ROOT / "docs")), 50)
        self.assertEqual(check(ROOT / "docs"), [])

    def test_valid_page(self):
        self.assertEqual(self.page("# T\n\n[self](index.md#t) [q](questions.md) `[x](no.md)`\n" + SOURCES), "")

    def test_sources_link_and_date(self):
        self.assertIn("no Sources section", self.page("# T\n"))
        found = self.page("# T\n\n## Sources\n\nA book.\n")
        self.assertIn("no link", found)
        self.assertIn("no check date", found)

    def test_level_page_needs_sources_but_navigation_does_not(self):
        self.page("# T\n" + SOURCES)
        self.assertEqual(self.page("# Nav\n", "nav/index.md"), "")
        self.assertIn("no Sources", self.page("# L\n", "x/levels/01-understand/index.md"))

    def test_broken_link_and_secret(self):
        found = self.page("# T\n\n[a](missing.md) [b](../../outside.md)\n\nAKIA" + "A" * 16 + SOURCES)
        self.assertEqual(found.count("M4"), 2)
        self.assertIn("M6", found)

    def test_example_links_in_code_are_ignored(self):
        self.assertEqual(self.page('# T\n\n```markdown title="Example"\n[a](missing.md)\n```\n' + SOURCES), "")


if __name__ == "__main__":
    unittest.main()
