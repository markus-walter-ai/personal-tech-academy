# Pre-commit learning verification

> [CONTENT_RULES.md](CONTENT_RULES.md) has priority. Only a broken Must rule, or a reader question that the page does not answer, blocks a commit. Other findings are recommendations.

DID-28 / RES-10. This is a semantic quality gate followed by a deterministic evidence check. The verifier is a skill. The Knowledge Creator pilot can invoke it in a separate model request; live activation and human evaluation are still required.

## Authoring workflow

```mermaid
flowchart TD
    A[Draft in workspace] --> B[Technical and didactic review]
    B --> V[Verify as a new learner]
    V -->|Needs revision| R[Repair specific findings]
    R --> V
    V -->|Unresolved blocker or exhausted budget| X[Blocked: no commit or push]
    V -->|Ready| E[Evidence receipt for exact files]
    E --> C[Pre-commit check and commit]
    C --> P[Pre-push check and PR]
    P --> I[CI receipt and build checks]
    I --> H[Owner-authorized checked merge]
```

The semantic verifier must read the resulting lesson before any commit-creating operation. Use a separate reviewer context if available; otherwise disclose self-review. The default is three total reviews. Fix material problems, then verify again. If blocked, retain the draft outside a commit and report the issue. Do not waive known failures.

### What the reviewer must demonstrate

For each concept, explain it back from the lesson alone. Trace the smallest example from concrete input to output. Check a failure/contrast and a transfer question. Look at the figure and trace its arrows. Check structure and first-use definitions. Verify the technical claims from primary sources. The skill contains the full rubric. A navigation page or metadata-only change may have legitimately non-applicable dimensions; record why.

Example of a blocking finding: a chapter says that a queue decouples services but never shows a message, when the producer returns, or what a worker does. Repair it with order 42, one queued notification, the worker receiving the job later, and a small labeled diagram. Verify that a learner can predict what happens if the worker is down. Merely adding the word "example" does not repair it.

### Evidence receipt

Copy templates/review/learning-verification.json to a unique file under reviews/learning-verification/. Replace every placeholder with actual evidence. The receipt contains a READY decision, reviewer mode, number of rounds, fixed findings, check-specific evidence and test limitations. It maps each changed tracked file in docs/ to its exact Git blob ID; deletions use the string deleted. Review-only notes named review.md are excluded from the receipt file scope. Include supporting assets, metadata and navigation. The same receipt can cover multiple files if its evidence identifies each relevant scope. Keep personal learning records and secrets out of receipts.

Use a new receipt or update a receipt in the same change; old unchanged receipts do not count. A stale blob ID cannot satisfy a later version of the file. The receipt is deliberately separate from the public docs directory.

### Local workflow

From the repository root, stage the reviewed files (including new assets) and inspect the staged manifest:

```sh
git add <reviewed-files>
python scripts/check_learning_review.py --staged --manifest
```

Fill in the receipt using those Git blob IDs. Stage the receipt, then run:

```sh
git add reviews/learning-verification/<unique-id>.json
python scripts/check_learning_review.py --staged
git commit -m "Add reviewed learning content"
python scripts/check_learning_review.py --base origin/main --head HEAD
```

Run the semantic gate again if a file changes after review. Optional repository-local hooks run the staged check automatically before a commit and the branch check before a push. Install them once per local clone after checking whether you already have a custom hooksPath:

```sh
git config --local --get core.hooksPath
git config --local core.hooksPath .githooks
```

If you have existing hooks, integrate these checks into them rather than overwrite them. The push hook expects the remote tracking main ref to exist. Fetch it first if missing. It checks actual pushed branch revisions against their merge base with remote main. Direct pushes to main remain prohibited by the authoring policy. Hooks require Git and Python 3; they are not installed automatically.

### Connector-only and future Research Agent workflow

A remote API does not execute local hooks. The worker must prepare the complete draft, run the semantic verifier, repair and verify, then compute exact Git blob IDs (or create unreferenced Git blobs, without a commit). Prepare the receipt and include it in the same Git tree and commit as the verified files. Verify the final content before updating the branch ref. Do not use a file creation API that commits individual lesson files before semantic verification. Record the base revision, checks and review mode in the PR. A blocked request cannot create or push a learning-content commit. The bounded worker is implemented under agents/knowledge_creator.py; activation and live evaluation are separate.

### CI and limits

CI checks every PR from its merge base to its head, with full Git history available. It rejects missing, stale, malformed or non-ready receipts for changes in docs/ (except review.md). It checks that applicable review dimensions have evidence and that no failed test is declared in a ready receipt. The unit tests run scripts/check_content_rules.py for sources, dates, links and key patterns; a violation fails the build. scripts/check_lesson_limits.py prints hints for level pages and does not fail the build. Existing content is not retroactively required to have receipts. Local hooks are convenience guards and can be bypassed; branch protection and human review are separate settings.

No deterministic checker can establish that a paragraph is understandable or that a reported review really happened. A receipt is an attestation tied to file content, not a cryptographic proof of reviewer identity or timing. Do not claim that a build validates the pedagogy. Actual runtime, browser/tablet/mobile and learner tests must be reported separately. Known failures or missing essential evidence block readiness. The deterministic CI gate makes no LLM calls. The separately opt-in Knowledge Creator workflow uses paid API calls and does not publish automatically.

## Cold-start evidence (DID-29–31)

First isolate the actual page prefix through its overview and reading path, before the first worked example or lab. Answer four questions using only that prefix: what is the topic, why does it matter, what are its main families or parts, and what is the first useful reading step? Cite the actual section or wording. If it is just navigation, unexplained jargon, or fictional actors before their context, request revision. Next review the example label, actor introductions, and the division between core content and lookup reference. In the existing receipt, put prefix teach-back in comprehension, example introduction in minimal_examples, and core/reference separation in structure. These additions require no receipt format migration. The pilot also checks the opening heading order and nonempty sections, but cannot prove clarity. Do not use heading presence as semantic evidence. Keep the existing bounded repair loop.

## Depth and scope evidence (DID-32–35)

Read the selected scope before reviewing. For each current-level essential, find its actual core section, mechanism, worked input/action/result and failure or limit. Test transfer. Check the baseline-to-solution progression and distinguish recognition-only or future depth. Do not require deep dives for every historical term. The worker checks exact essential coverage keys, a real heading in the core page and nonempty mechanism/example/limit evidence. This verifies completeness of the review record, not semantic truth. Record the evidence in structure and scope/consistency checks. Missing or falsely claimed depth is a blocker.

Merge behavior: the owner authorizes routine learning PRs to merge after the semantic receipt and successful exact-head CI. This does not certify human comprehension. Keep required reviews and the rules in AUTO_MERGE.md; if native auto-merge is unavailable, merge only an explicitly checked green PR via the PR API.
