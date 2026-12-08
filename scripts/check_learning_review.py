"""Check review receipts against exact staged or proposed learning-file blobs.

This gate checks evidence coverage and freshness, not the truth of a semantic review.
"""
import argparse
import json
import re
import subprocess
from pathlib import PurePosixPath

DIMENSIONS = (
    "comprehension", "minimal_examples", "visuals", "structure",
    "language", "technical_accuracy", "transfer", "consistency",
)
TESTS = ("sources", "runtime", "rendering", "automated", "human_learner")
RECEIPT_DIR = "reviews/learning-verification/"
BLOB = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})\Z")


class ReviewError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ReviewError(message)


def git(*args):
    return subprocess.check_output(["git", *args])


def learning_path(path):
    return path.startswith("docs/") and PurePosixPath(path).name != "review.md"


def receipt_path(path):
    return (path.startswith(RECEIPT_DIR)
            and "/" not in path[len(RECEIPT_DIR):]
            and path.endswith(".json"))


def changed_files(base, head=None):
    if head is None:
        raw = git("diff", "--cached", "--name-status", "-z", "--no-renames", base, "--")
    else:
        raw = git("diff", "--name-status", "-z", "--no-renames", base, head, "--")
    fields = raw.decode("utf-8").split("\0")
    require(fields[-1] == "", "Malformed Git diff")
    fields = fields[:-1]
    require(len(fields) % 2 == 0, "Malformed Git diff fields")
    result = {}
    for status, path in zip(fields[::2], fields[1::2]):
        require(status in ("A", "M", "D", "T"), f"Unsupported or unresolved change: {status} {path}")
        result[path] = status
    return result


def blob_spec(path, head):
    return (head or "") + ":" + path


def manifest(changes, head=None):
    return {path: ("deleted" if status == "D" else
                   git("rev-parse", "--verify", blob_spec(path, head)).decode().strip())
            for path, status in sorted(changes.items()) if learning_path(path)}


def evidence_text(value):
    return (isinstance(value, str) and bool(value.strip())
            and "REPLACE" not in value and "{{" not in value)


def verify_receipt(receipt, path):
    require(isinstance(receipt, dict), f"{path}: receipt must be an object")
    require(receipt.get("version") == 1, f"{path}: unsupported receipt version")
    require(receipt.get("decision") == "ready", f"{path}: decision must be ready")
    require(receipt.get("reviewer_mode") in ("separate_reviewer", "self_review", "human_review"),
            f"{path}: declare actual reviewer mode")
    rounds = receipt.get("rounds")
    require(type(rounds) is int and 1 <= rounds <= 3, f"{path}: invalid review count")
    require(receipt.get("blocking_findings") == [], f"{path}: unresolved blocking findings")
    for field in ("revisions", "limitations"):
        values = receipt.get(field)
        require(isinstance(values, list) and all(evidence_text(v) for v in values),
                f"{path}: {field} must be a list of concrete statements")
    files = receipt.get("files")
    require(isinstance(files, dict) and bool(files), f"{path}: missing file identities")
    for name, blob in files.items():
        require(learning_path(name) and ".." not in PurePosixPath(name).parts,
                f"{path}: invalid learning path {name}")
        require(isinstance(blob, str) and (blob == "deleted" or BLOB.fullmatch(blob)),
                f"{path}: invalid Git blob identity for {name}")
    for field, names, statuses in (
        ("checks", DIMENSIONS, {"pass", "not_applicable"}),
        ("tests", TESTS, {"pass", "not_run", "not_applicable"}),
    ):
        items = receipt.get(field)
        require(isinstance(items, dict) and set(items) == set(names),
                f"{path}: {field} must include every required dimension")
        for name, item in items.items():
            require(isinstance(item, dict) and item.get("status") in statuses
                    and evidence_text(item.get("evidence")),
                    f"{path}: missing or invalid evidence for {field}.{name}")
    return files


def verify_coverage(expected, receipts):
    covered = set()
    for path, receipt in receipts.items():
        files = verify_receipt(receipt, path)
        covered.update(name for name, blob in files.items() if expected.get(name) == blob)
    missing = sorted(set(expected) - covered)
    require(not missing, "Missing or stale READY review receipt for:\n  " + "\n  ".join(missing))


def check(base, head, manifest_only=False):
    changes = changed_files(base, head)
    expected = manifest(changes, head)
    if manifest_only:
        print(json.dumps(expected, indent=2, ensure_ascii=False))
        return
    receipts = {}
    for path, status in changes.items():
        if receipt_path(path) and status != "D":
            try:
                receipts[path] = json.loads(git("show", blob_spec(path, head)))
            except (ValueError, UnicodeError) as exc:
                raise ReviewError(f"{path}: invalid JSON receipt") from exc
    verify_coverage(expected, receipts)
    print(f"Learning review gate: {len(expected)} changed learning files covered "
          f"by {len(receipts)} changed receipts. Semantic quality remains a review responsibility.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--manifest", action="store_true")
    args = parser.parse_args()
    if args.staged:
        require(args.head is None, "--head is not valid with --staged")
        check("HEAD", None, args.manifest)
    else:
        head = args.head or "HEAD"
        base = git("merge-base", args.base, head).decode().strip()
        require(bool(base), "No merge base found; fetch the base revision")
        check(base, head, args.manifest)


if __name__ == "__main__":
    try:
        main()
    except (ReviewError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise SystemExit(f"Learning review gate failed: {exc}")
