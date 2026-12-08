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
        "parent": "parent", "type": "pattern", "rationale": "Fixture parent"}
CATALOGUE = {"parent": {"title": "Parent", "directory": "parent"}}


def event():
    return {"action": "labeled", "label": {"name": "research"},
            "repository": {"owner": {"login": "owner"}}, "sender": {"login": "owner"},
            "issue": {"number": 17, "user": {"login": "owner"}, "state": "open",
                      "body": "### Topic\n\nTest Pattern\n\n### Focus\n\nExamples\n\n### Target level\n\n1 – Awareness"}}


def candidate():
    items = []
    for path in sorted(kc.REQUIRED | {kc.LEVEL + "/solutions/one.md"}):
        content = '[{"fixture":true}]' if path.endswith(".yml") else (
            "# Fixture\n\nA worked example.\n\n[One](" + SOURCES[0] + ")\n[Two](" + SOURCES[1] + ")\n")
        items.append({"path": path, "content": content})
    return {"files": items}


def ready(final=False):
    result = {"decision": "ready", "findings": []}
    if final:
        result["checks"] = {name: {"status": "pass", "evidence": "Synthetic evidence: " + name}
                            for name in kc.DIMENSIONS}
    return result


class FakeProvider:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.roles = []

    def call(self, role, task, data, **kwargs):
        self.roles.append(role)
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
            lambda e: e["issue"].update(body=e["issue"]["body"].replace("1 – Awareness", "3 – Implementation")),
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
            ("levels/01-awareness/units/evil.md", "<script>bad()</script>"),
            ("levels/01-awareness/units/evil.md", "![x](https://example.org/image.png)"),
            ("levels/01-awareness/units/evil.md", "[bad](javascript:alert(1))"),
            ("levels/01-awareness/units/evil.md", "[unknown](https://unretrieved.example/)")
        ):
            raw = candidate()
            raw["files"].append({"path": path, "content": content})
            with self.subTest(path=path, content=content), self.assertRaises(kc.Blocked):
                kc.validate_draft(raw, RESEARCH)

    def test_repair_then_ready(self):
        provider = FakeProvider([PLAN, RESEARCH, candidate(), ready(),
                                 {"decision": "needs_revision", "findings": ["Add observable result"]},
                                 candidate(), ready(), ready(True)])
        folder, meta, files, checks, rounds, revisions, _, _ = kc.generate(
            provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertEqual(rounds, 2)
        self.assertEqual(len(revisions), 1)
        self.assertEqual(set(checks), set(kc.DIMENSIONS))
        self.assertFalse(folder.exists(), "No materialization before READY return")
        self.assertEqual(provider.roles.count("Learning Content Verifier"), 2)
        self.assertEqual(meta["available_levels"], [1])

    def test_exhausted_budget_never_writes(self):
        rejected = {"decision": "needs_revision", "findings": ["Still unclear"]}
        provider = FakeProvider([PLAN, RESEARCH, candidate(), rejected, candidate(), rejected, candidate(), rejected])
        with self.assertRaisesRegex(kc.Blocked, "Repair budget exhausted"):
            kc.generate(provider, kc.request_from_event(event()), CATALOGUE, self.root)
        self.assertFalse((self.root / "docs/parent/test-pattern").exists())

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
