---
name: add-new-technology
description: End-to-end workflow when the owner asks in a chat to add a new technology or topic to the Academy.
---
# add-new-technology

CONTENT_RULES.md has priority. No Research issue and no API key are needed.

1. **Place it.** Run `python scripts/knowledge_engine.py` and look for an existing topic. Choose one parent and a stable kebab-case ID.
2. **Plan it.** Write the four-line topic plan: reader question, chapters, depth, deviation. Derive the chapters from the reader question, not from a template.
3. **Choose the format.** Free form is the default. Use levels only when a large topic needs separate steps. For competing technologies, one page that compares them is often enough; give a technology its own topic when it needs its own explanation.
4. **Research.** Use primary sources with date and version. Note what you could not check.
5. **Write.** Use the Should rules as help. Show real examples with results. Explain reasons and when they no longer apply. Load other skills only when they help.
6. **Check.** Run the commands in AGENTS.md. `python scripts/check_lesson_limits.py <pages>` prints optional hints. Look at the page at phone width. Then use verify-learning-content.
7. **Ship.** Write the receipt, push the feature branch, open the pull request with the topic plan and untested points, and merge after green CI (AUTO_MERGE.md). Tell the owner what to read first.
