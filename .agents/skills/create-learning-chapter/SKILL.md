---
name: create-learning-chapter
description: create learning chapter for Personal Tech Academy.
---
# create-learning-chapter

CONTENT_RULES.md has priority. This skill gives help, not extra obligations.
Read AGENTS.md, architecture, requirements and applicable schemas/templates first.
1. Use templates/topic and templates/level, preserve existing content and IDs.
2. Write simple English explanations using official technical terms; progressive depth from overview to production and expertise. Include diagrams, examples, trade-offs and appropriate failures.
3. Link prerequisites, alternatives, related topics and sources. Keep solutions separate; available levels reflect complete assets only.

4. Apply the guided course pattern in LEARNING_DESIGN.md and templates/unit/index.md. Use the curriculum, prerequisite, explanation, visualization and didactic review skills before publishing.

Write actual technical content in each level index using the orientation-first template: direct definition, motivation, concept overview, labeled example, mechanism, boundaries and self-checks. A curriculum overview or link list does not satisfy the requirement.

Apply WRITING_STANDARD.md and the simplified-technical-english and define-technical-terms skills. Use English templates. Keep the chapter substantive and self-contained.

Apply VISUAL_DESIGN.md and the shared templates. Keep the full chapter visible. Use suitable native cards and reviewed interactive models without adding arbitrary scripts.

Apply DID-26 for architecture principles and patterns. Insert a concrete AWS example immediately after the vendor-neutral explanation using templates/unit/concrete-technology-example.md. Keep the generic explanation self-contained and existing examples intact.

Apply DID-27: use the hybrid diagram format decision and the diagram templates. Preserve technical explanations, captions and accessible alternative text. Do not replace every Mermaid diagram automatically.

Before any commit or push, hand the complete draft and referenced examples/diagrams to verify-learning-content (DID-28). Repair blocking findings and submit the revision again. Do not create the commit until the final review is ready and its exact file receipt is prepared.

Apply orient-learner (DID-29–31). Topic and theory level begin with What it is and Overview. A Level 4 (Build) lab begins with What you will build and Overview. A Level 3 (Decide) page begins with What you will decide and Overview. Explicitly introduce fictional or real examples and all actors. Split long historical/provider catalogues into optional units, preserve knowledge, and keep the core self-contained.

DID-33–35: Apply derive-problem and create-technology-deep-dive. Show intended result, baseline failure, correction and remaining limit after orientation. Teach the selected essentials with mechanism, example result and failure/limit. Do not equate catalogue entries with a deep dive. Compare alternatives with compare-technologies.

## Learning Design v3: lesson recipe (takes precedence)

Write every theory level page with templates/level/index.md and LEARNING_DESIGN.md v3:

1. Plan first: list candidate ideas and sort them into essential (3 to 6 at Level 1), recognition and deferred. Order the essentials so that each builds on the previous one. Write one key-idea sentence per essential. If the key ideas alone do not tell the story, re-plan before writing.
2. Write "What it is" (3 to 5 plain sentences plus a key-idea box) and "Overview" (one map diagram with at most 7 boxes, one sentence per box, numbered path with minutes).
3. Write one step per essential, always in the step shape: question title, key idea, at most 150 words, at most 2 definition boxes placed directly before first use, one visual with caption question, one small concrete example, at most one warning box, one quick check.
4. Finish with "Putting it together", "Check your understanding" (5 to 8 mixed questions, see design-assessments), "Next steps" and "Sources".
5. Count before handing over: prose words, sentence length, terms per step, warning boxes, diagram nodes. Fix every broken limit in LEARNING_DESIGN.md section 3. Remove the anti-patterns in section 4.
