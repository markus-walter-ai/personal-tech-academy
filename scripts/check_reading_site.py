"""Check static assets and the three teaching model placeholders in the built site."""
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.widgets = set()
        self.assets = set()
        self.fallback = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "data-academy-widget" in values:
            self.widgets.add(values["data-academy-widget"])
        if "academy-fallback" in values.get("class", "").split():
            self.fallback += 1
        for name in ("src", "href"):
            if name in values:
                self.assets.add(values[name])


def load(path):
    parser = Page()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def main():
    site = Path("site")
    base = site / "cloud-infrastructure/container-orchestration/kubernetes/levels"
    for asset in ("stylesheets/academy.css", "javascripts/academy.js"):
        if not (site / asset).is_file():
            raise SystemExit(f"Missing built asset: {asset}")
    for directory, widget in (
        ("01-awareness", "reconciliation"),
        ("02-understanding", "scheduler"),
        ("04-production", "hpa"),
    ):
        page = load(base / directory / "index.html")
        if widget not in page.widgets or page.fallback < 1:
            raise SystemExit(f"Missing widget or static fallback: {widget}")
        for asset in ("stylesheets/academy.css", "javascripts/academy.js"):
            if not any(url.split("?")[0].endswith(asset) for url in page.assets):
                raise SystemExit(f"Missing asset link in {directory}: {asset}")
    print("Reading site assets, widget placeholders and fallback markup verified")


if __name__ == "__main__":
    main()
