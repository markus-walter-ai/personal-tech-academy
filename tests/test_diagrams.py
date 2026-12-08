"""Regression tests for the DID-27 static SVG validator."""
import tempfile
import unittest
from pathlib import Path
from scripts.check_diagrams import DiagramError, collect, validate_svg, check_site

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="480" height="250"
viewBox="0 0 480 250" role="img" aria-labelledby="title description">
<title id="title">Flow</title><desc id="description">A request flows to the service.</desc>
<rect x="1" y="1" width="40" height="30"/>
</svg>"""

class DiagramTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.docs = self.root / "docs"
        self.path = self.docs / "topic" / "diagrams" / "flow.svg"
        self.path.parent.mkdir(parents=True)
        self.path.write_text(SVG, encoding="utf-8")
        self.page = self.path.parent.parent / "index.md"
        self.page.write_text("![Request flow](diagrams/flow.svg){ .academy-diagram }\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_valid(self):
        validate_svg(self.path)
        pages, assets = collect(self.docs)
        self.assertEqual(len(assets), 1)
        self.assertEqual(len(pages), 1)

    def test_reject_active_and_external_svg(self):
        for extra in ('<script>alert(1)</script>', '<rect onload="x"/>',
                      '<image href="https://example.com/a.png"/>',
                      '<path marker-end="url(https://example.com/a)"/>',
                      '<path marker-end="url(#missing)"/>'):
            with self.subTest(extra=extra):
                self.path.write_text(SVG.replace("</svg>", extra + "</svg>"), encoding="utf-8")
                with self.assertRaises(DiagramError):
                    validate_svg(self.path)

    def test_missing_alt(self):
        self.page.write_text("![](diagrams/flow.svg){ .academy-diagram }", encoding="utf-8")
        with self.assertRaises(DiagramError):
            collect(self.docs)

    def test_missing_asset(self):
        self.path.unlink()
        with self.assertRaises(DiagramError):
            collect(self.docs)

    def test_built_reference(self):
        site = self.root / "site"
        target = site / "topic" / "diagrams" / "flow.svg"
        target.parent.mkdir(parents=True)
        target.write_bytes(self.path.read_bytes())
        html = target.parent.parent / "index.html"
        html.write_text('<img class="academy-diagram" src="diagrams/flow.svg" alt="Request flow">', encoding="utf-8")
        pages, _ = collect(self.docs)
        check_site(self.docs, site, pages)
        html.write_text('<img class="academy-diagram" src="diagrams/flow.svg" alt="">', encoding="utf-8")
        with self.assertRaises(DiagramError):
            check_site(self.docs, site, pages)

if __name__ == "__main__":
    unittest.main()
