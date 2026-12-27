"""Check the Must rules in CONTENT_RULES.md that a script can decide (M3, M4, M6).

Usage: python scripts/check_content_rules.py
The unit tests run the same check on the repository, so a violation fails CI.
"""
from pathlib import Path
import re
import sys
from urllib.parse import unquote

import yaml

SECRET = re.compile(r"sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
                    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
GENERATED = {"questions.md"}  # written by the knowledge engine


def without_code(text):
    text = re.sub(r"^( *)(```|~~~).*?^\1\2[^\n]*$", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def teaching_pages(docs):
    """Level pages, and all pages of free-form topics."""
    pages = set(docs.glob("**/levels/0*/index.md"))
    for path in docs.rglob("topic.yml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data.get("reader_question") and not data["available_levels"]:
            pages.update(p for p in path.parent.glob("*.md") if p.name != "review.md")
    return sorted(pages)


def source_problems(text):
    parts = re.split(r"^#{2,3} (?:Primary |Official )?(?:Sources|References)\b[^\n]*$", text, flags=re.M | re.I)
    if len(parts) < 2:
        return ["M3: no Sources section"]
    problems = []
    if not re.search(r"https?://", parts[-1]):
        problems.append("M3: no link in the Sources section")
    if not re.search(r"\b20\d\d-\d\d-\d\d\b", parts[-1]):
        problems.append("M3: no check date (YYYY-MM-DD) in the Sources section")
    return problems


def link_problems(path, text, docs):
    problems = []
    for target in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", without_code(text)):
        if re.match(r"[a-z][a-z0-9+.-]*:|#|//", target, re.I):
            continue
        goal = (path.parent / unquote(target.split("#")[0].split("?")[0])).resolve()
        if goal.name in GENERATED and goal.parent.is_dir():
            continue
        if not goal.exists() or not goal.is_relative_to(docs.resolve()):
            problems.append(f"M4: broken link {target}")
    return problems


def check(docs):
    problems = []
    teaching = set(teaching_pages(docs))
    for path in sorted(p for p in docs.rglob("*") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found = ["M6: possible secret"] if SECRET.search(text) else []
        if path.suffix == ".md":
            found += link_problems(path, text, docs)
        if path in teaching:
            found += source_problems(text)
        problems += [f"{path.relative_to(docs.parent)}: {item}" for item in found]
    return problems


def main():
    problems = check(Path(__file__).resolve().parents[1] / "docs")
    print("\n".join(problems) or "Content rules M3, M4 and M6: no violation found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
