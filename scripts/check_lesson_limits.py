"""Measure a level page against the hard limits in LEARNING_DESIGN.md v3, section 3.

Usage: python scripts/check_lesson_limits.py docs/.../levels/01-understand/index.md [...]

The script counts structure, words, sentence length, terms and boxes. It cannot judge
whether the text is understandable. Exit code 1 means at least one limit is broken.
"""
import re
import sys
from pathlib import Path

REQUIRED = ["Overview", "Putting it together", "Check your understanding", "Next steps", "Sources"]
MAX_WORDS = {1: 1500}
DEFAULT_MAX_WORDS = 2500
MAX_SENTENCE = 20
MAX_TERMS_PER_STEP = 2
MAX_TERMS_L1 = 10
MAX_NODES = 7


def level_of(path):
    match = re.search(r"levels/(\d\d)-", str(path))
    return int(match.group(1)) if match else None


def sections(text):
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


def prose_lines(text):
    """Return prose lines: no code, tables, headings, box markers or list of links."""
    out = []
    for line in strip_code(text).splitlines():
        s = line.strip()
        if not s or s.startswith(("|", "#", "!!!", "???", "*Example used")):
            continue
        s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        s = re.sub(r"`[^`]*`", "code", s)
        s = re.sub(r"^[-*\d.]+\s+", "", s)
        out.append(s)
    return out


def words(lines):
    return sum(len(re.findall(r"[A-Za-z0-9][\w'./-]*", line)) for line in lines)


def sentences(lines):
    result = []
    for line in lines:
        for sentence in re.split(r"(?<=[.!?])\s+", line.replace("*", "")):
            count = len(re.findall(r"[A-Za-z0-9][\w'./-]*", sentence))
            if count:
                result.append((count, sentence))
    return result


def mermaid_nodes(block):
    ids = set()
    if block.lstrip().startswith("sequenceDiagram"):
        ids.update(re.findall(r"^\s*participant\s+(\w+)", block, flags=re.M))
        return ids
    for match in re.finditer(r"\b([A-Za-z]\w*)\s*[\[\({]", block):
        ids.add(match.group(1))
    return ids


def check(path):
    return check_text(Path(path).read_text(encoding="utf-8"), level_of(path), str(path))


def check_text(text, level, label="lesson"):
    """Check lesson text for a given level; returns (summary, problems, notes)."""
    path = label
    problems, notes = [], []
    secs = sections(text)
    names = [name for name, _ in secs]

    first = {3: "What you will decide", 4: "What you will build"}.get(level, "What it is")
    if not names or names[0] != first:
        problems.append(f"first section must be '{first}'")
    for name in REQUIRED:
        if name not in names:
            problems.append(f"missing section '{name}'")
    steps = [(n, body) for n, body in secs if n.startswith("Step ")]
    if not 3 <= len(steps) <= 6:
        problems.append(f"{len(steps)} steps (expected 3 to 6)")

    total_terms = 0
    for name, body in steps:
        terms = len(re.findall(r'^!!! note "Definition:', body, flags=re.M))
        total_terms += terms
        checks = {
            "key idea box": body.count('!!! tip "Key idea"') == 1,
            "quick check": "??? question" in body,
            "visual": "```mermaid" in body or re.search(r"^\|.+\|$", body, flags=re.M) or ".svg" in body,
            "question title": name.rstrip().endswith("?"),
        }
        for label, ok in checks.items():
            if not ok:
                problems.append(f"{name}: missing {label}")
        if terms > MAX_TERMS_PER_STEP:
            problems.append(f"{name}: {terms} new terms (max {MAX_TERMS_PER_STEP})")
        warnings = len(re.findall(r'^!!! warning', body, flags=re.M))
        if warnings > 1:
            problems.append(f"{name}: {warnings} warning boxes (max 1)")
        prose = words(prose_lines(re.sub(r"^\s{4}.*$", "", body, flags=re.M)))
        if prose > 190:
            notes.append(f"{name}: about {prose} words of explanation (target at most 150)")

    if level == 1 and total_terms > MAX_TERMS_L1:
        problems.append(f"{total_terms} new terms on a Level 1 page (max {MAX_TERMS_L1})")

    core = "\n".join(body for name, body in secs if name not in ("Sources", "Next steps"))
    core_words = words(prose_lines(core))
    limit = MAX_WORDS.get(level, DEFAULT_MAX_WORDS)
    if core_words > limit:
        problems.append(f"core prose {core_words} words (max {limit})")

    long_ones = [s for s in sentences(prose_lines(core)) if s[0] > MAX_SENTENCE]
    for count, sentence in long_ones:
        problems.append(f"sentence with {count} words: {sentence[:70]}...")

    for block in re.findall(r"```mermaid\n(.*?)```", text, flags=re.S):
        nodes = mermaid_nodes(block)
        if len(nodes) > MAX_NODES:
            problems.append(f"diagram with {len(nodes)} nodes (max {MAX_NODES})")

    caveats = len(re.findall(r"\bnot a (?:production|real|usable|deployed)\b|\bfictional\b", core, flags=re.I))
    if caveats > 2:
        problems.append(f"{caveats} disclaimer phrases (caveat overload)")

    questions = re.findall(r'^\?\?\? question', dict(secs).get("Check your understanding", ""), flags=re.M)
    if not 5 <= len(questions) <= 8:
        problems.append(f"{len(questions)} final check questions (expected 5 to 8)")

    summary = (f"{path}: level {level}, {len(steps)} steps, {total_terms} terms, "
               f"{core_words} core words, {len(questions)} final questions")
    return summary, problems, notes


def main(paths):
    failed = False
    for path in paths:
        summary, problems, notes = check(path)
        print(summary)
        for note in notes:
            print("  note:", note)
        for problem in problems:
            print("  FAIL:", problem)
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
