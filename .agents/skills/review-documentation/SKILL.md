---
name: review-documentation
description: review documentation for Personal Tech Academy.
---
# review-documentation

CONTENT_RULES.md has priority. This skill gives help, not extra obligations.
Read AGENTS.md, architecture, requirements and applicable schemas/templates first.
1. Check source support, accuracy, level appropriateness, clarity and redundancy; verify references, IDs and prerequisite graph.
2. Validate schemas, links, builds and runnable examples where available; report exact commands, results and unrun checks.
3. Check confidentiality, permissions and secrets. PR includes requirement IDs, skills/revision and risks; complete owner-authorized merges only under AUTO_MERGE.md.

4. For learning content require review-didactics and review-technical-accuracy; document remaining questions and unperformed learner/browser tests.

Distinguish content coverage from structural completeness. Explicitly report whether the entry page itself teaches the required concepts and whether links/build/learner tests were actually verified.

Review English consistency, definition syntax, renderer config, legacy exceptions and the corresponding skills/templates. Report test evidence; do not claim a visual check without rendering.

Read VISUAL_DESIGN.md. Check shared assets, model tests, built HTML, native navigation and the corresponding skills/templates. Report missing browser and learner evidence.

For DID-26, review every relevant principle for a paired AWS example or an explicit exception. Check the concrete-technology-example template, sources, application responsibilities, limitations, and authoring contract alignment. Document per-section coverage and unverified checks in the PR.

Apply DID-27: verify format selection, local static SVG assets, alt text, captions, visual grammar, no executable or external SVG content, and source and built-site validator results. Do not confuse XML/HTML validation with visual rendering. Record actual browser evidence separately.

Complete the specialized documentation review, then invoke verify-learning-content as the final semantic pre-commit gate. Record exact file identities and evidence with the receipt template. Check the staged/final branch receipt before commit/push. A missing or stale receipt is not a valid review.
