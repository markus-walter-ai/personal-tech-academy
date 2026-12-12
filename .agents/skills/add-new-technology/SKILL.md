---
name: add-new-technology
description: End-to-end workflow when the owner asks in a chat to add a new technology or topic to the Academy.
---
# add-new-technology

Use this when the owner asks, in any chat, to add a new technology, topic or level. It is the supervised authoring path; no Research issue and no API key are needed.

1. **Read the contract.** AGENTS.md, LEARNING_DESIGN.md v3, WRITING_STANDARD.md, VISUAL_DESIGN.md, templates/topic and templates/level, and the skills listed in AGENTS.md for "New/update topic".
2. **Place it.** Run `python scripts/knowledge_engine.py` and inspect existing topics. Reuse a canonical topic if it exists. Choose the parent and a stable kebab-case ID.
3. **Choose the topic kind.** Two or more competing technologies: create an overview topic (`level_model: overview`, levels 1 and 3) plus one technology topic per solution. One technology: a single technology topic (LEARNING_DESIGN.md section 7, "Overview topics and technology topics").
4. **Plan the scope.** Sort ideas into essential (3 to 6 per level), recognition and deferred. Write one key-idea sentence per essential. The key ideas alone must tell the story.
5. **Choose levels.** Default path from `profile/learning-goals.yml`: 1 Understand, 2 Trace, 3 Decide. Build (4) and Operate (5) only when the owner asks or the topic's `target_path` includes them. Never mark a level available before its page, exercises, assessment, interview questions and solutions exist.
6. **Research.** Use official primary sources with date and version.
7. **Write.** Apply the minimal-example rule (show requests, tokens, certificates, policies, code checks as minimal real instances with results). Topic page as Level 0 (Map). Each level page with templates/level/index.md and the step shape. Level 3 uses the Decide recipe. Follow the diagram toolbox, role classes (`templates/diagrams/mermaid-classes.md`) and page components in LEARNING_DESIGN.md section 6; link technology topics with `!!! abstract "Deep dive: ..."` boxes instead of repeating them. Records in exercises.yml, assessment.yml and interview-questions.yml with IDs `<topic>-l<level>-...`.
8. **Check.** `python scripts/check_lesson_limits.py <each level index>`, `python -m unittest discover -s tests`, `python scripts/knowledge_engine.py`, `python scripts/check_diagrams.py`. Then run verify-learning-content (key idea, cold-start and limits tests) and repair at most twice.
9. **Receipt.** Write reviews/learning-verification/<id>.json from the template with real evidence; validate with `python scripts/check_learning_review.py --staged`.
10. **Ship.** Feature branch, push, open the PR (requirement IDs, checks, unrun tests, risks), wait for green CI on the exact head and merge it (AUTO_MERGE.md, owner preference 2026-12-12). Report the PR link and what the owner can read first.
