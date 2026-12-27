import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_lesson_limits as limits  # noqa: E402

REFERENCE = ROOT / "docs/security/iam/m2m-auth/levels/01-understand/index.md"


class LessonLimitTests(unittest.TestCase):
    def test_reference_lesson_passes(self):
        _, problems, _ = limits.check(REFERENCE)
        self.assertEqual(problems, [])

    def test_broken_lesson_fails(self):
        text = (
            "# Topic\n\n## Overview\n\nThis is a fictional example, not a production design. "
            "This sentence is deliberately much too long because it keeps adding words without any real need at all, and it still continues with even more extra words here.\n\n"
            "## Step 1: Without a question\n\n"
            '!!! note "Definition: A"\n\n    a\n\n'
            '!!! note "Definition: B"\n\n    b\n\n'
            '!!! note "Definition: C"\n\n    c\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "levels/01-understand/index.md"
            path.parent.mkdir(parents=True)
            path.write_text(text, encoding="utf-8")
            _, problems, _ = limits.check(path)
        joined = "\n".join(problems)
        for expected in ("What it is", "Putting it together", "steps", "3 new terms",
                         "question title", "key idea", "sentence with", "final check questions"):
            self.assertIn(expected, joined)


    def test_diagram_table_and_code_limits(self):
        wide_lr = "```mermaid\nflowchart LR\n    A[a] --> B[b] --> C[c] --> D[d] --> E[e]\n```\n"
        crowded = ("```mermaid\nsequenceDiagram\n" + "".join(f"    participant P{i}\n" for i in range(5))
                   + "".join("    P0->>P1: m\n" for _ in range(9)) + "```\n")
        table = "| a | b | c | d | e |\n|---|---|---|---|---|\n| 1 | 2 | 3 | 4 | 5 |\n"
        code = '```python title="Python: long block"\n' + "x = 1\n" * 16 + "```\n"
        _, problems, _ = limits.check_text("# T\n\n## What it is\n\n" + wide_lr + crowded + table + code, 1)
        joined = "\n".join(problems)
        for expected in ("left-to-right diagram with 5 nodes", "sequence with 5 participants",
                         "sequence with 9 messages", "table with 5 columns", "code block with 16 lines"):
            self.assertIn(expected, joined)

    def test_code_block_needs_title(self):
        untitled = "```sql\nCREATE UNIQUE INDEX k ON t (a);\n```\n"
        titled = '```sql title="SQL: unique index"\nCREATE UNIQUE INDEX k ON t (a);\n```\n'
        _, problems, _ = limits.check_text("# T\n\n## What it is\n\n" + untitled, 1)
        self.assertTrue([p for p in problems if "without title" in p])
        _, problems, _ = limits.check_text("# T\n\n## What it is\n\n" + titled, 1)
        self.assertFalse([p for p in problems if "without title" in p])

    def test_headings_inside_code_are_not_sections(self):
        text = '# T\n\n## What it is\n\n```markdown title="File"\n## Context\n```\n\n## Overview\n'
        self.assertEqual([name for name, _ in limits.sections(text)], ["What it is", "Overview"])

    def test_hints_block_only_in_strict_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "levels/01-understand/index.md"
            path.parent.mkdir(parents=True)
            path.write_text("# T\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(limits.main([str(path)]), 0)
                self.assertEqual(limits.main(["--strict", str(path)]), 1)

    def test_class_lines_are_not_nodes(self):
        lr = ("```mermaid\nflowchart LR\n    A[a] --> B[b]\n    class A caller\n"
              "    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46\n```\n")
        _, problems, _ = limits.check_text("# T\n\n## What it is\n\n" + lr, 1)
        self.assertFalse([p for p in problems if "diagram" in p])


if __name__ == "__main__":
    unittest.main()
