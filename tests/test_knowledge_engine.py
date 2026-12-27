import json
from pathlib import Path
import shutil
import tempfile
import tomllib
import unittest

import yaml

from scripts.knowledge_engine import KnowledgeError, LEVELS, generate, scan

ROOT = Path(__file__).resolve().parents[1]


class KnowledgeEngineTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()
        (self.docs / "index.md").write_text("# Home\n", encoding="utf-8")
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        (self.root / "zensical.toml").write_text(
            '[project]\nsite_name = "Test"\ndocs_dir = "docs"\nsite_dir = "site"\n',
            encoding="utf-8"
        )

    def topic(self, tid, directory=None, parent=None, levels=(), prerequisites=(), relations=(),
              level_model=None):
        folder = self.docs / (directory or tid)
        folder.mkdir(parents=True, exist_ok=True)
        data = dict(id=tid, title=tid.upper(), parent=parent, type="concept",
                    available_levels=list(levels), prerequisites=list(prerequisites),
                    relations=list(relations), tags=[])
        if level_model:
            data["level_model"] = level_model
        (folder / "topic.yml").write_text(yaml.safe_dump(data), encoding="utf-8")
        (folder / "index.md").write_text(f"# {tid}\n\nOriginal content.\n", encoding="utf-8")
        for level in levels:
            self.assets(folder, tid, level)
        return folder

    def assets(self, folder, tid, level):
        folder = folder / "levels" / f"{level:02d}-{LEVELS[level].lower()}"
        folder.mkdir(parents=True)
        (folder / "index.md").write_text(
            '# Lesson\n\n??? question "Quick check: Is this a test?"\n\n    Yes, it is a fixture.\n',
            encoding="utf-8")
        (folder / "solutions").mkdir()
        for filename, template in [
            ("exercises.yml", "exercises.yml"),
            ("interview-questions.yml", "interview-questions.yml"),
            ("assessment.yml", "assessment.yml"),
        ]:
            item = yaml.safe_load((ROOT / "templates/level" / template).read_text(encoding="utf-8"))[0]
            item.update(topic_id=tid, level=level, id=f"{tid}-l{level}-{filename.split('.')[0]}")
            (folder / filename).write_text(yaml.safe_dump([item]), encoding="utf-8")
            (folder / item["solution_path"]).write_text("# Solution\n", encoding="utf-8")

    def scan(self):
        return scan(self.docs, self.root / "schemas")

    def snapshot(self):
        return {p.relative_to(self.docs): p.read_bytes() for p in self.docs.rglob("*") if p.is_file()}

    def test_existing_repository_seed(self):
        k = scan(ROOT / "docs", ROOT / "schemas")
        self.assertIn("oauth2", k.topics)
        self.assertIn("oauth2", k.children("authorization"))

    def test_generation_semantic_nav_backlinks_and_no_source_changes(self):
        self.topic("root")
        self.topic("alpha", directory="elsewhere", parent="root", levels=(1, 2))
        self.topic("beta", parent="root", levels=(1,), prerequisites=[
            {"topic_id": "alpha", "min_level": 2}
        ], relations=[{"type": "related", "topic_id": "alpha"}])
        before = self.snapshot()
        k = self.scan()
        self.assertEqual(k.children("root"), ["alpha", "beta"])
        stage = generate(self.root, k)
        self.assertEqual(before, self.snapshot())
        alpha = (stage / "elsewhere/index.md").read_text(encoding="utf-8")
        self.assertIn("Original content.", alpha)
        self.assertIn("Backlinks", alpha)
        self.assertIn("[BETA](../beta/index.md)", alpha)
        self.assertNotIn("planned", alpha)
        beta = (stage / "beta/index.md").read_text(encoding="utf-8")
        self.assertIn("../elsewhere/levels/02-trace/index.md", beta)
        level = (stage / "elsewhere/levels/02-trace/index.md").read_text(encoding="utf-8")
        self.assertIn("../01-understand/index.md", level)
        nav = tomllib.loads((self.root / "zensical.generated.toml").read_text(encoding="utf-8"))["project"]["nav"]
        self.assertEqual(nav[1]["ROOT"][1]["ALPHA"][0], "elsewhere/index.md")
        graph = json.loads((stage / "_academy/graph.json").read_text(encoding="utf-8"))
        self.assertEqual(len(graph["nodes"]), 3)
        self.assertIn({"prerequisite": ["alpha", 2], "dependent": ["beta", 1]}, graph["learning_edges"])
        first = {p.relative_to(stage): p.read_bytes() for p in stage.rglob("*") if p.is_file()}
        generate(self.root, k)
        self.assertEqual(first, {p.relative_to(stage): p.read_bytes() for p in stage.rglob("*") if p.is_file()})
        self.assertEqual(before, self.snapshot())

    def test_duplicate_topic(self):
        self.topic("one")
        self.topic("one", directory="other")
        with self.assertRaisesRegex(KnowledgeError, "Duplicate topic ID"):
            self.scan()

    def test_invalid_schema(self):
        folder = self.topic("one")
        (folder / "topic.yml").write_text("id: one\n", encoding="utf-8")
        with self.assertRaisesRegex(KnowledgeError, "required property"):
            self.scan()

    def test_duplicate_yaml_key(self):
        folder = self.topic("one")
        with (folder / "topic.yml").open("a", encoding="utf-8") as handle:
            handle.write("id: other\n")
        with self.assertRaisesRegex(KnowledgeError, "Duplicate YAML key"):
            self.scan()

    def test_missing_parent(self):
        self.topic("one", parent="absent")
        with self.assertRaisesRegex(KnowledgeError, "missing parent target"):
            self.scan()

    def test_missing_relation(self):
        self.topic("one", relations=[{"type": "related", "topic_id": "absent"}])
        with self.assertRaisesRegex(KnowledgeError, "missing related target"):
            self.scan()

    def test_parent_cycle(self):
        self.topic("one", parent="two")
        self.topic("two", parent="one")
        with self.assertRaisesRegex(KnowledgeError, "Cyclic parent"):
            self.scan()

    def test_learning_cycle_through_implicit_lower_levels(self):
        self.topic("one", prerequisites=[{"topic_id": "two", "min_level": 2}])
        self.topic("two", prerequisites=[{"topic_id": "one", "min_level": 2}])
        with self.assertRaisesRegex(KnowledgeError, "Cyclic learning prerequisite"):
            self.scan()

    def test_topic_cycle_may_be_valid_at_different_levels(self):
        self.topic("one", prerequisites=[{"topic_id": "two", "min_level": 1, "for_level": 3}])
        self.topic("two", prerequisites=[{"topic_id": "one", "min_level": 1, "for_level": 3}])
        self.scan()

    def test_related_cycle_is_allowed(self):
        self.topic("one", relations=[{"type": "related", "topic_id": "two"}])
        self.topic("two", relations=[{"type": "related", "topic_id": "one"}])
        self.scan()

    def test_missing_prerequisite_content_is_marked(self):
        self.topic("one")
        self.topic("two", levels=(1,), prerequisites=[{"topic_id": "one", "min_level": 2}])
        stage = generate(self.root, self.scan())
        self.assertIn("Target level is planned", (stage / "two/index.md").read_text(encoding="utf-8"))
        self.assertIn("missing content", (stage / "_academy/dependencies.md").read_text(encoding="utf-8"))

    def test_non_cumulative_levels(self):
        self.topic("one", levels=(2,))
        with self.assertRaisesRegex(KnowledgeError, "cumulative"):
            self.scan()

    def test_decide_branch_after_trace(self):
        self.topic("one", levels=(1, 2, 3))
        stage = generate(self.root, self.scan())
        trace = (stage / "one/levels/02-trace/index.md").read_text(encoding="utf-8")
        self.assertIn("../03-decide/index.md", trace)
        self.assertIn("Next: Level 3 – Decide", trace)
        self.assertNotIn("05-operate", trace)
        self.assertNotIn("04-build", trace)
        decide = (stage / "one/levels/03-decide/index.md").read_text(encoding="utf-8")
        self.assertIn("[Previous level](../02-trace/index.md)", decide)

    def test_decide_requires_trace(self):
        self.topic("one", levels=(1, 3))
        with self.assertRaisesRegex(KnowledgeError, "cumulative"):
            self.scan()

    def test_operate_requires_build(self):
        self.topic("one", levels=(1, 2, 5))
        with self.assertRaisesRegex(KnowledgeError, "cumulative"):
            self.scan()

    def test_overview_topic_has_understand_and_decide(self):
        self.topic("umbrella", levels=(1, 3), level_model="overview", prerequisites=[
            {"topic_id": "tech", "min_level": 2, "for_level": 3}])
        self.topic("tech", parent="umbrella", levels=(1, 2))
        k = self.scan()
        self.assertIn((("tech", 2), ("umbrella", 3)), list(k.learning.edges))
        stage = generate(self.root, k)
        understand = (stage / "umbrella/levels/01-understand/index.md").read_text(encoding="utf-8")
        self.assertIn("Next: Level 3 – Decide", understand)
        overview = (stage / "umbrella/index.md").read_text(encoding="utf-8")
        self.assertNotIn("Level 2 – Trace", overview)
        decide = (stage / "umbrella/levels/03-decide/index.md").read_text(encoding="utf-8")
        self.assertIn("[Previous level](../01-understand/index.md)", decide)

    def test_overview_topic_rejects_build_levels(self):
        self.topic("umbrella", levels=(1, 2), level_model="overview")
        with self.assertRaisesRegex(KnowledgeError, "cumulative"):
            self.scan()

    def test_question_bank_collects_all_questions(self):
        self.topic("one", levels=(1, 2))
        stage = generate(self.root, self.scan())
        bank = (stage / "one/questions.md").read_text(encoding="utf-8")
        self.assertIn('??? question "Quick check: Is this a test?"', bank)
        self.assertIn("    Yes, it is a fixture.", bank)
        self.assertIn("### Quiz and interview", bank)
        self.assertIn("### Exercise:", bank)
        self.assertIn("Level 2 – Trace", bank)
        self.assertIn("[All questions of this topic](questions.md)", (stage / "one/index.md").read_text(encoding="utf-8"))
        nav = tomllib.loads((self.root / "zensical.generated.toml").read_text(encoding="utf-8"))["project"]["nav"]
        self.assertIn({"All questions": "one/questions.md"}, nav[1]["ONE"])

    def test_summary_and_glossary(self):
        folder = self.topic("one", levels=(1,))
        (folder / "levels/01-understand/index.md").write_text(
            '# Lesson\n\n## What it is\n\n!!! tip "Key idea"\n\n    First idea.\n\n'
            '## Step 1: Why?\n\n!!! tip "Key idea"\n\n    Second idea.\n\n'
            '!!! note "Definition: Widget"\n\n    A widget is a small part.\n',
            encoding="utf-8")
        stage = generate(self.root, self.scan())
        page = (stage / "one/levels/01-understand/index.md").read_text(encoding="utf-8")
        self.assertTrue(page.startswith('# Lesson\n\n??? abstract "Summary: the key ideas of this page"'))
        self.assertIn("1. **What it is.** First idea.", page)
        self.assertIn("2. **Why?** Second idea.", page)
        glossary = (stage / "_academy/glossary.md").read_text(encoding="utf-8")
        self.assertIn("## Widget", glossary)
        self.assertIn("A widget is a small part.", glossary)

    def test_level_records_are_optional_but_not_empty(self):
        folder = self.topic("one", levels=(1,)) / "levels/01-understand"
        for name in ("exercises.yml", "assessment.yml", "interview-questions.yml"):
            (folder / name).unlink()
        stage = generate(self.root, self.scan())
        bank = (stage / "one/questions.md").read_text(encoding="utf-8")
        self.assertIn("Is this a test?", bank)
        self.assertNotIn("### Exercise:", bank)
        (folder / "exercises.yml").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(KnowledgeError, "Missing or empty file"):
            self.scan()

    def free(self, tid, text, **kwargs):
        folder = self.topic(tid, **kwargs)
        path = folder / "topic.yml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["reader_question"] = "How does it work?"
        path.write_text(yaml.safe_dump(data), encoding="utf-8")
        (folder / "index.md").write_text(text, encoding="utf-8")
        return folder

    def test_free_form_topic_with_extra_page(self):
        folder = self.free("free", '# Free\n\n!!! note "Definition: Gadget"\n\n    A gadget is small.\n\n'
                           '??? question "Why?"\n\n    Because.\n')
        (folder / "details.md").write_text('# More details\n\n??? question "How?"\n\n    Like this.\n',
                                           encoding="utf-8")
        self.topic("two", levels=(1,), prerequisites=[{"topic_id": "free"}])
        k = self.scan()
        self.assertIn((("free", 0), ("two", 1)), list(k.learning.edges))
        stage = generate(self.root, k)
        page = (stage / "free/index.md").read_text(encoding="utf-8")
        self.assertNotIn("Learning levels", page)
        self.assertIn("[All questions of this topic](questions.md)", page)
        bank = (stage / "free/questions.md").read_text(encoding="utf-8")
        self.assertIn('"Why?"', bank)
        self.assertIn('"How?"', bank)
        self.assertIn("## Gadget", (stage / "_academy/glossary.md").read_text(encoding="utf-8"))
        nav = tomllib.loads((self.root / "zensical.generated.toml").read_text(encoding="utf-8"))["project"]["nav"]
        self.assertIn({"More details": "free/details.md"}, nav[1]["FREE"])
        self.assertIn("[FREE](../free/index.md)", (stage / "two/index.md").read_text(encoding="utf-8"))
        order = (stage / "_academy/dependencies.md").read_text(encoding="utf-8")
        self.assertNotIn("missing content", order)

    def test_free_form_page_without_questions_and_prerequisite_cycle(self):
        self.free("free", "# Free\n\nText.\n")
        stage = generate(self.root, self.scan())
        self.assertFalse((stage / "free/questions.md").exists())
        self.free("free", "# Free\n", prerequisites=[{"topic_id": "other"}])
        self.free("other", "# Other\n", prerequisites=[{"topic_id": "free"}])
        with self.assertRaisesRegex(KnowledgeError, "Cyclic learning"):
            self.scan()

    def test_prerequisite_level_must_match_the_format(self):
        self.free("free", "# Free\n")
        self.topic("two", levels=(1,), prerequisites=[{"topic_id": "free", "min_level": 1}])
        with self.assertRaisesRegex(KnowledgeError, "omit min_level"):
            self.scan()

    def test_unknown_follow_up(self):
        folder = self.topic("one", levels=(1,))
        path = folder / "levels/01-understand/interview-questions.yml"
        items = yaml.safe_load(path.read_text(encoding="utf-8"))
        items[0]["follow_up_questions"] = ["missing"]
        path.write_text(yaml.safe_dump(items), encoding="utf-8")
        with self.assertRaisesRegex(KnowledgeError, "missing follow-up"):
            self.scan()

    def test_solution_outside_level_rejected(self):
        folder = self.topic("one", levels=(1,))
        path = folder / "levels/01-understand/exercises.yml"
        items = yaml.safe_load(path.read_text(encoding="utf-8"))
        items[0]["solution_path"] = "../../index.md"
        path.write_text(yaml.safe_dump(items), encoding="utf-8")
        with self.assertRaisesRegex(KnowledgeError, "solution must stay"):
            self.scan()


if __name__ == "__main__":
    unittest.main()
