"""Validate the static teaching SVG subset and its references (DID-27).

This is a structural and safety check, not a visual or accessibility audit.
"""
import argparse
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

NS = "{http://www.w3.org/2000/svg}"
TAGS = {"svg", "title", "desc", "defs", "marker", "path", "g", "rect",
        "circle", "ellipse", "line", "polyline", "polygon", "text", "tspan"}
ATTRS = set("""id width height viewBox role aria-labelledby x y x1 y1 x2 y2
    cx cy r rx ry d points fill stroke stroke-width stroke-linecap
    stroke-linejoin stroke-dasharray fill-opacity stroke-opacity opacity
    marker-end marker-start markerWidth markerHeight markerUnits refX refY
    orient font-family font-size font-weight text-anchor transform dx dy""".split())
MARKER = re.compile(r"url\(#([A-Za-z][\w-]*)\)")
IMAGE = re.compile(r"!\[([^\]\n]+)\]\((diagrams/[a-z0-9-]+\.svg)\)\s*\{\s*\.academy-diagram\s*\}")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.svg")

class DiagramError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise DiagramError(message)

def validate_svg(path):
    data = path.read_text(encoding="utf-8")
    require(len(data) <= 200_000, f"{path}: SVG too large")
    require(not re.search(r"<!DOCTYPE|<!ENTITY|<\?", data, re.I),
            f"{path}: declarations/entities prohibited")
    root = ET.fromstring(data)
    require(root.tag == NS + "svg", f"{path}: invalid SVG root")
    try:
        vb = [float(n) for n in root.attrib["viewBox"].split()]
        w, h = float(root.attrib["width"]), float(root.attrib["height"])
    except (KeyError, ValueError) as exc:
        raise DiagramError(f"{path}: missing/invalid dimensions") from exc
    require(len(vb) == 4 and vb[:2] == [0, 0] and vb[2:] == [w, h]
            and 0 < w <= 2000 and 0 < h <= 3000, f"{path}: invalid viewBox")
    for tag in ("title", "desc"):
        n = root.find(NS + tag)
        require(n is not None and bool("".join(n.itertext()).strip()),
                f"{path}: missing {tag}")
    ids, markers, refs = set(), set(), set()
    for element in root.iter():
        require(element.tag in {NS + tag for tag in TAGS},
                f"{path}: prohibited element {element.tag}")
        for key, value in element.attrib.items():
            require(key in ATTRS, f"{path}: prohibited attribute {key}")
            if key in {"marker-end", "marker-start"}:
                m = MARKER.fullmatch(value)
                require(m is not None, f"{path}: non-local marker")
                refs.add(m.group(1))
            else:
                require(not re.search(r"url\s*\(|javascript:|https?:|data:", value, re.I),
                        f"{path}: external or executable attribute")
            if key == "id":
                require(value not in ids, f"{path}: duplicate ID")
                ids.add(value)
                if element.tag == NS + "marker":
                    markers.add(value)
    require(refs <= markers, f"{path}: unresolved marker reference")
    require(root.get("role") == "img" and root.get("aria-labelledby"),
            f"{path}: missing image accessibility metadata")
    require(set(root.get("aria-labelledby").split()) <= ids,
            f"{path}: unresolved aria-labelledby")

def collect(docs):
    assets = {p.resolve() for p in docs.rglob("*.svg") if p.parent.name == "diagrams"}
    referenced = set()
    pages = {}
    for page in docs.rglob("*.md"):
        content = page.read_text(encoding="utf-8")
        matches = list(IMAGE.finditer(content))
        require(content.count(".academy-diagram") == len(matches),
                f"{page}: malformed SVG embedding or missing alt text")
        for match in matches:
            alt, src = match.groups()
            require(bool(alt.strip()), f"{page}: empty alt")
            asset = (page.parent / src).resolve()
            require(asset in assets and NAME.fullmatch(asset.name),
                    f"{page}: missing or invalid local diagram {src}")
            require(not (page.parent / src).is_symlink(), f"{page}: symlink diagram")
            referenced.add(asset)
            pages.setdefault(page, []).append((asset, alt))
    require(referenced == assets, f"Unreferenced diagram assets: {assets - referenced}")
    return pages, assets

class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "img" and "academy-diagram" in values.get("class", "").split():
            self.images.append(values)

def check_site(docs, site, pages):
    for source, expected in pages.items():
        relative = source.relative_to(docs)
        html = site / (relative if relative.name == "index.md"
                       else relative.with_suffix("") / "index.md")
        html = html.with_suffix(".html")
        require(html.is_file(), f"Missing page: {html}")
        parser = Images()
        parser.feed(html.read_text(encoding="utf-8"))
        actual = set()
        for img in parser.images:
            src = urlsplit(img.get("src", ""))
            require(not src.scheme and not src.netloc and bool(src.path),
                    f"{html}: non-local diagram URL")
            dest = (html.parent / unquote(src.path)).resolve()
            require(dest.is_relative_to(site.resolve()) and dest.is_file(),
                    f"{html}: missing built diagram {src.path}")
            require(bool(img.get("alt", "").strip()), f"{html}: missing alt text")
            actual.add(dest)
        targets = {(site / asset.relative_to(docs.resolve())).resolve()
                   for asset, _ in expected}
        require(actual == targets, f"{html}: built diagram references differ from source")
        for asset, _ in expected:
            dest = site / asset.relative_to(docs.resolve())
            require(dest.read_bytes() == asset.read_bytes(), f"{dest}: changed SVG asset")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path)
    args = parser.parse_args()
    docs = Path("docs")
    pages, assets = collect(docs)
    for asset in sorted(assets):
        validate_svg(asset)
    for template in sorted(Path("templates/diagrams").glob("*.svg")):
        validate_svg(template)
    if args.site:
        check_site(docs, args.site, pages)
    print(f"Validated {len(assets)} teaching SVGs in {len(pages)} pages"
          + (" and built references" if args.site else ""))

if __name__ == "__main__":
    try:
        main()
    except (DiagramError, ET.ParseError, OSError) as exc:
        raise SystemExit(str(exc))
