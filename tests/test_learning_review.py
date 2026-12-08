"""Regression tests for the learning verification evidence gate."""
import copy
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_learning_review import (
    DIMENSIONS, TESTS, ReviewError, check, changed_files, git, manifest, verify_coverage,
)


def ready(files):
    return {
        "version": 1, "decision": "ready", "reviewer_mode": "self_review",
        "rounds": 2, "files": files,
        "checks": {name: {"status": "pass", "evidence": "Fixture evidence for " + name}
                   for name in DIMENSIONS},
        "tests": {name: {"status": "not_run", "evidence": "Fixture, no execution claimed"}
                  for name in TESTS},
        "blocking_findings": [], "revisions": ["Fixture repair"], "limitations": [],
    }


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.expected = {"docs/topic/index.md": "a" * 40, "docs/topic/old.md": "deleted"}
        self.receipt = ready(dict(self.expected))

    def test_ready_and_deletion(self):
        verify_coverage(self.expected, {"review.json": self.receipt})

    def test_missing_and_stale(self):
        with self.assertRaises(ReviewError):
            verify_coverage(self.expected, {})
        self.receipt["files"]["docs/topic/index.md"] = "b" * 40
        with self.assertRaises(ReviewError):
            verify_coverage(self.expected, {"review.json": self.receipt})

    def test_blocker_and_invalid_evidence(self):
        for field, value in (("decision", "needs_revision"), ("blocking_findings", ["Missing example"]),
                             ("rounds", 4), ("reviewer_mode", "unknown")):
            with self.subTest(field=field):
                receipt = copy.deepcopy(self.receipt)
                receipt[field] = value
                with self.assertRaises(ReviewError):
                    verify_coverage(self.expected, {"review.json": receipt})
        receipt = copy.deepcopy(self.receipt)
        receipt["checks"]["minimal_examples"]["evidence"] = "REPLACE"
        with self.assertRaises(ReviewError):
            verify_coverage(self.expected, {"review.json": receipt})
        receipt = copy.deepcopy(self.receipt)
        receipt["tests"]["runtime"]["status"] = "failed"
        with self.assertRaises(ReviewError):
            verify_coverage(self.expected, {"review.json": receipt})

    def test_unrelated_change(self):
        verify_coverage({}, {})


class GitGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cwd = Path.cwd()
        os.chdir(self.temp.name)
        self.addCleanup(self.restore)
        git("init", "-q")
        git("config", "user.email", "test@example.invalid")
        git("config", "user.name", "Test")
        Path("README.md").write_text("base\n", encoding="utf-8")
        git("add", "README.md")
        git("commit", "-qm", "base")
        self.base = git("rev-parse", "HEAD").decode().strip()
        self.page = Path("docs/topic/index.md")
        self.page.parent.mkdir(parents=True)
        self.page.write_text("A minimal example.\n", encoding="utf-8")
        git("add", str(self.page))
        self.receipt = Path("reviews/learning-verification/test.json")
        self.receipt.parent.mkdir(parents=True)

    def restore(self):
        os.chdir(self.cwd)
        self.temp.cleanup()

    def stage_receipt(self):
        expected = manifest(changed_files("HEAD"))
        self.receipt.write_text(json.dumps(ready(expected)), encoding="utf-8")
        git("add", str(self.receipt))
        return expected

    def test_staged_and_committed_diff(self):
        with self.assertRaises(ReviewError):
            check("HEAD", None)
        expected = self.stage_receipt()
        self.assertIn(str(self.page), expected)
        with contextlib.redirect_stdout(io.StringIO()):
            check("HEAD", None)
        # An unstaged edit must not change the result of a staged check.
        self.page.write_text("Unstaged revision.\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            check("HEAD", None)
        git("commit", "-qm", "reviewed content")
        with contextlib.redirect_stdout(io.StringIO()):
            check(self.base, "HEAD")
        git("add", str(self.page))
        with self.assertRaises(ReviewError):
            check("HEAD", None)
        git("commit", "-qm", "simulate bypass")
        with self.assertRaises(ReviewError):
            check(self.base, "HEAD")

    def test_deleted_page_needs_review(self):
        self.stage_receipt()
        git("commit", "-qm", "reviewed")
        self.page.unlink()
        git("add", "-u", str(self.page))
        expected = manifest(changed_files("HEAD"))
        self.assertEqual(expected[str(self.page)], "deleted")
        with self.assertRaises(ReviewError):
            check("HEAD", None)
        self.stage_receipt()
        with contextlib.redirect_stdout(io.StringIO()):
            check("HEAD", None)


if __name__ == "__main__":
    unittest.main()
