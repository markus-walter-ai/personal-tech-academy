"""Offline tests for the Knowledge Creator pilot; no API calls."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents import knowledge_creator as kc

SOURCES = ["https://example.org/primary-one", "https://example.org/primary-two"]
RESEARCH = {"sources": SOURCES, "notes": "Synthetic fixture only", "retrieved": "2026-12-08"}
PLAN = {"decision": "create", "id": "test-pattern", "title": "Test Pattern",
        "parent": "parent", "type": "pattern", "rationale": "Fixture parent",
        "coverage": {"essential": [{"name": "Example mechanism", "reason": "Core objective"}],
                     "recognition": [], "deferred": []}}
CATALOGUE = {"parent": {"title": "Parent", "directory": "parent"}}


def event():
    return {"action": "labeled", "label": {"name": "research"},
            "repository": {"owner": {"login": "owner"}}, "sender": {"login": "owner"},
            "issue": {"number": 17, "user": {"login": "owner"}, "state": "open",
                      "body": "### Topic\n\nTest Pattern\n\n### Focus\n\nExamples\n\n### Target level\n\n1 – Understand"}}


def lesson():
    """A minimal Level 1 page that follows the v3 lesson recipe."""
    step = ("## Step {n}: How does part {n} work?\n\n"
            '!!! tip "Key idea"\n\n    Part {n} does one clear thing.\n\n'
            "Part {n} takes an input and returns a result.\n\n"
            "| Input | Result |\n|---|---|\n| a | b |\n\n"
            "*What does part {n} return?*\n\n"
            '??? question "Quick check: What does part {n} return?"\n\n    It returns b.\n\n')
    questions = "".join('??? question "{0}. Question {0}?"\n\n    Answer {0}.\n\n'.format(i) for i in range(1, 6))
    return ("# Fixture: Understand\n\n## What it is\n\nA plain explanation.\n\n"
            '!!! tip "Key idea"\n\n    One sentence.\n\n'
            "## Overview\n\nTwo approaches. Read the core first.\n\n"
            + "".join(step.format(n=n) for n in (1, 2, 3))
            + "## Putting it together\n\nThe parts work in order.\n\n"
            + "## Check your understanding\n\n" + questions
            + "## Next steps\n\nPractice.\n\n## Sources\n\n"
            + "[One](" + SOURCES[0] + ")\n[Two](" + SOURCES[1] + ")\n")


def candidate():
    items = []
    for path in sorted(kc.REQUIRED | {kc.LEVEL + "/solutions/one.md"}):
        content = '[{"fixture":true}]' if path.endswith(".yml") else (
            "# Fixture\n\nA worked example.\n\n[One](" + SOURCES[0] + ")\n[Two](" + SOURCES[1] + ")\n")
        if path == "index.md":
            content = ("# Fixture\n\n## What it is\n\nA plain explanation.\n\n"
                       "## Overview\n\nTwo approaches. Read the core first.\n\n"
                       "## Worked example\n\nA worked example.\n\n"
                       "[One](" + SOURCES[0] + ")\n[Two](" + SOURCES[1] + ")\n")
        if path == kc.LEVEL + "/index.md":
            content = lesson()
        items.append({"path": path, "content": content})
    return {"files": items}


def ready(final=False):
    result = {"decision": "ready", "findings": []}
    if final:
        result["checks"] = {name: {"status": "pass", "evidence": "Synthetic evidence: " + name}
                            for name in kc.DIMENSIONS}
        result["depth_coverage"] = {"Example mechanism": {"section": "## Step 1: How does part 1 work?",
            "mechanism": "Synthetic mechanism evidence", "example": "Synthetic example evidence",
            "limit": "Synthetic limitation evidence"}}
    return result


def cold_ready():
    return {"decision": "ready", "findings": [],
            "evidence": {path: "Synthetic prefix evidence" for path in
                         ("index.md", kc.LEVEL + "/index.md")}}


class FakeProvider:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.roles = []
        self.inputs = []

    def call(self, role, task, data, **kwargs):
        self.roles.append(role)
        self.inputs.append((role, data))
        return next(self.outputs)


class CreatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        parent = self.root / "docs" / "parent"
        parent.mkdir(parents=True)
        (parent / "index.md").write_text("# Parent\n", encoding="utf-8")

    def test_owner_approval_and_scope(self):
        self.assertEqual(kc.request_from_event(event())["level"], 1)
        for modify in (
            lambda e: e["sender"].update(login="stranger"),
            lambda e: e["issue"]["user"].update(login="stranger"),
            lambda e: e["label"].update(name="other"),
            lambda e: e["issue"].update(body=e["issue"]["body"].replace("1 – Understand", "4 – Build")),
        ):
            e = event()
            modify(e)
            with self.assertRaises(kc.Blocked):
                kc.request_from_event(e)

    def test_duplicate_and_invalid_parent(self):
        for change in ({"id": "parent"}, {"id": "../escape"}, {"parent": "unknown"}):
            with self.assertRaises(kc.Blocked):
                kc.plan_topic({**PLAN, **change}, CATALOGUE, self.root)

    def test_allowlisted_paths_and_static_markdown(self):
        self.assertEqual(len(kc.validate_draft(candidate(), RESEARCH)), len(kc.REQUIRED) + 1)
        for path, content in (
            ("../../.github/workflows/evil.yml", "x"),
            ("levels/01-understand/units/evil.md", "<script>bad()</script>"),
            ("levels/01-understand/units/evil.md", "![x](https://example.org/image.png)"),
            ("levels/01-understand/units/evil.md", "[bad](javascript:alert(1))"),
            ("levels/01-understand/units/evil.md", "[unknown](https://unretrieved.example/)")
        ):
            raw = candidate()
            raw["files"].append({"path": path, "content": content})
            with self.subTest(path=path, content=content), self.assertRaises(kc.Blocked):
                kc.validate_draft(raw, RESEARCH)

    def test_repair_then_ready(self):
        provider = FakeProvider([PLAN, RESEARCH, candidate(), cold_ready(), ready(),
                                 {"decision": "needs_revision", "findings": ["Add observable result"]},
                                 candidate(), cold_ready(), ready(), ready(True)])
        folder, meta, files, checks, rounds, revisions, _, _ = kc.generate(
            provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertEqual(rounds, 2)
        self.assertEqual(len(revisions), 1)
        self.assertEqual(set(checks), set(kc.DIMENSIONS))
        self.assertFalse(folder.exists(), "No materialization before READY return")
        self.assertEqual(provider.roles.count("Learning Content Verifier"), 2)
        self.assertEqual(provider.roles.count("Cold-start Orientation Reviewer"), 2)
        for role, data in provider.inputs:
            if role == "Cold-start Orientation Reviewer":
                self.assertEqual(set(data), {"prefixes"})
                self.assertTrue(all("Worked example" not in p for p in data["prefixes"].values()))
        self.assertIn("Cold-start review", checks["comprehension"]["evidence"])
        self.assertIn("Essential depth", checks["structure"]["evidence"])
        self.assertIn("Example mechanism", checks["consistency"]["evidence"])
        self.assertEqual(meta["available_levels"], [1])

    def test_exhausted_budget_never_writes(self):
        rejected = {"decision": "needs_revision", "findings": ["Still unclear"]}
        provider = FakeProvider([PLAN, RESEARCH, candidate(), rejected, candidate(), rejected, candidate(), rejected])
        with self.assertRaisesRegex(kc.Blocked, "Repair budget exhausted"):
            kc.generate(provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertFalse((self.root / "docs/parent/test-pattern").exists())

    def test_lesson_recipe_limits_reject_old_style_page(self):
        raw = candidate()
        for item in raw["files"]:
            if item["path"] == kc.LEVEL + "/index.md":
                item["content"] = ("# Fixture\n\n## What it is\n\nA plain explanation.\n\n"
                                   "## Overview\n\nTwo approaches.\n\n## Worked example\n\nDetails.\n\n"
                                   "[One](" + SOURCES[0] + ")\n[Two](" + SOURCES[1] + ")\n")
        with self.assertRaisesRegex(kc.Blocked, "Lesson recipe limits failed"):
            kc.validate_draft(raw, RESEARCH)

    def test_orientation_guard(self):
        valid = "# Topic\n\n## What it is\n\nDefinition.\n\n## Overview\n\nMap.\n\n## Example\n\nDetails.\n"
        self.assertNotIn("Details", kc.orientation_prefix(valid, "index.md"))
        for invalid in (
            "# Topic\n\nExample first.\n\n## What it is\n\nDefinition.\n\n## Overview\n\nMap.",
            "# Topic\n\n## Overview\n\nMap.\n\n## What it is\n\nDefinition.",
            "# Topic\n\n## What it is\n\n## Overview\n\nMap.",
            "# Topic\n\n```text\n## What it is\nDefinition.\n## Overview\nMap.\n```",
            "# Topic\n\n## What it is\n\nDefinition.\n\n## Overview\n\n## Example\n\nDetails.",
            "# Topic\n\n## What it is\n\nDefinition.\n\n## Overview\n\nMap but no next section.",
        ):
            with self.subTest(invalid=invalid), self.assertRaises(kc.Blocked):
                kc.orientation_prefix(invalid, "index.md")
        raw = candidate()
        raw["files"][next(i for i, f in enumerate(raw["files"]) if f["path"] == "index.md")]["content"] = "# Topic\n\nExample first."
        with self.assertRaises(kc.Blocked):
            kc.validate_draft(raw, RESEARCH)

    def test_cold_start_rejection_skips_full_review(self):
        rejected = {"decision": "needs_revision", "findings": ["Overview lacks meaning"]}
        provider = FakeProvider([PLAN, RESEARCH, candidate(), rejected,
                                 candidate(), cold_ready(), ready(), ready(True)])
        _, _, _, _, rounds, revisions, _, _ = kc.generate(
            provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertEqual(rounds, 2)
        self.assertIn("Overview lacks meaning", revisions[0])
        self.assertEqual(provider.roles.count("Technical and Didactic Reviewer"), 1)

    def test_missing_cold_start_evidence_blocks(self):
        with self.assertRaises(kc.Blocked):
            kc.cold_start_evidence({"evidence": {"index.md": "Only one page"}},
                                   {"index.md": "a", kc.LEVEL + "/index.md": "b"})

    def test_coverage_plan_is_bounded_and_distinct(self):
        scope = kc.validate_coverage_plan(PLAN)
        self.assertEqual(len(scope["essential"]), 1)
        for modify in (
            lambda p: p.pop("coverage"),
            lambda p: p["coverage"].update(essential=[]),
            lambda p: p["coverage"].update(essential=[{"name": "item" + str(i), "reason": "x"} for i in range(7)]),
            lambda p: p["coverage"].update(recognition=[{"name": "example mechanism", "reason": "duplicate"}]),
            lambda p: p["coverage"].update(deferred=[{"name": "future", "reason": ""}]),
        ):
            plan = copy.deepcopy(PLAN)
            modify(plan)
            with self.assertRaises(kc.Blocked):
                kc.validate_coverage_plan(plan)

    def test_depth_evidence_requires_exact_essentials_and_core_heading(self):
        scope = kc.validate_coverage_plan(PLAN)
        files = kc.validate_draft(candidate(), RESEARCH)
        self.assertIn("Example mechanism", kc.verify_depth_coverage(ready(True), scope, files))
        for modify in (
            lambda r: r.pop("depth_coverage"),
            lambda r: r["depth_coverage"].clear(),
            lambda r: r["depth_coverage"]["Example mechanism"].update(section="## Invented"),
            lambda r: r["depth_coverage"]["Example mechanism"].update(example=""),
            lambda r: r["depth_coverage"].update(extra={"section": "## Step 1: How does part 1 work?"}),
        ):
            result = ready(True)
            modify(result)
            with self.assertRaises(kc.Blocked):
                kc.verify_depth_coverage(result, scope, files)

    def test_missing_depth_evidence_requests_repair(self):
        incomplete = ready(True)
        del incomplete["depth_coverage"]
        provider = FakeProvider([PLAN, RESEARCH, candidate(), cold_ready(), ready(), incomplete,
                                 candidate(), cold_ready(), ready(), ready(True)])
        _, _, _, _, rounds, revisions, _, _ = kc.generate(
            provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertEqual(rounds, 2)
        self.assertIn("Verification evidence rejection", revisions[0])

    def test_missing_verifier_evidence_blocks(self):
        result = ready(True)
        del result["checks"]["minimal_examples"]
        with self.assertRaises(kc.Blocked):
            kc.verify_checks(result)

    def test_current_contract_loads_all_mandatory_skills(self):
        root = Path(__file__).resolve().parents[1]
        contract = kc.load_contract(root)
        for name in kc.SKILLS:
            self.assertIn(".agents/skills/" + name + "/SKILL.md", contract)
        for skill_file in (root / ".agents/skills").glob("*/SKILL.md"):
            self.assertIn(skill_file.relative_to(root).as_posix(), contract)
        self.assertIn("templates/review/learning-verification.json", contract)
        self.assertLess(len(kc.pack(contract).encode()), kc.MAX_INPUT_BYTES)

    def test_adapter_payload_and_citations(self):
        import json
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size):
                return json.dumps({"status": "completed", "id": "test", "output": [
                    {"type": "web_search_call"},
                    {"type": "message", "content": [{"type": "output_text",
                       "text": "Test research", "annotations": [
                           {"type": "url_citation", "url": url} for url in SOURCES
                       ]}]}
                ]}).encode()
        with patch("agents.knowledge_creator.urllib.request.urlopen", return_value=Response()) as urlopen:
            p = kc.Responses("fixture-model", "fixture-key", {"AGENTS.md": "rules"})
            out = p.call("Research", "Search", {"topic": "Fixture"}, search=True)
            self.assertEqual(out["sources"], SOURCES)
            request = urlopen.call_args.args[0]
            payload = json.loads(request.data)
            self.assertEqual(payload["max_tool_calls"], 4)
            self.assertFalse(payload["store"])
            self.assertNotIn("fixture-key", request.data.decode())
            self.assertEqual(payload["tools"], [{"type": "web_search"}])


if __name__ == "__main__":
    unittest.main()
