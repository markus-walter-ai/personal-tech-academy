# Content rules

**This file has priority over every other rule about content, structure and didactics.** Other guides, skills and templates explain how to do something well. They do not add obligations.

There are three kinds of rules:

| Kind | Meaning | If you deviate |
|---|---|---|
| **Must** | needed for correctness, safety or navigation | fix it before the merge |
| **Should** | good practice for most topics | allowed; note the reason in one line in the review receipt |
| **Free** | depends on the topic | decide it in the topic plan |

Do not add a Must rule without a reason, a check and the owner's approval. If the reason disappears, remove the rule.

## Must

| ID | Rule | Reason | Check |
|---|---|---|---|
| M1 | Every topic has a stable ID and one parent. | Links and learning records refer to the ID. | knowledge engine |
| M2 | Each explanation has one home. Other pages link to it. | Copies become different over time. | reviewer |
| M3 | Every teaching page names its sources with links and a check date. | Technology changes, and the reader must be able to verify. | `check_content_rules.py` |
| M4 | Relative links work. | Broken links end the learning path. | `check_content_rules.py` |
| M5 | Facts are checked against the sources. Uncertain or untested points are marked. | A wrong lesson is worse than none. | reviewer |
| M6 | No secrets, personal data or confidential employer material. | The repository is public. | `check_content_rules.py` finds key patterns; reviewer checks the rest |
| M7 | Never invent sources, test results or learner feedback. | Readers rely on them. | reviewer |
| M8 | The page says at the start what it is about and which question it answers. | The reader must be able to decide quickly whether to read on. | reviewer |
| M9 | Another reading pass and a review receipt come before the merge. | Authors overlook their own gaps. | `check_learning_review.py` |
| M10 | The site builds without errors. | Otherwise nobody can read the content. | CI build |

A teaching page is a level page, or a page of a free-form topic. Navigation pages, quizzes and solutions need no own sources.

## Should

- Write simple English: short sentences, active voice, one term for one thing ([writing standard](WRITING_STANDARD.md)).
- Start with the big picture. Go into detail afterwards.
- Explain a new term in a visible definition box before you use it.
- Show the real thing: a request, a file, a command or a decision, with its result.
- Prefer one diagram that answers a question to several decorative ones ([visual design](VISUAL_DESIGN.md)).
- Look at diagrams at phone width. Use at most three nodes from left to right and at most three participants in a sequence. More become unreadable.
- Give the reason behind a technical rule or limit, and say when it no longer applies.
- For architecture topics, name trade-offs and the situation in which you would decide differently.
- Add a few questions with hidden answers, so that the reader can test himself.
- Add a concrete AWS example when it helps to understand the idea.
- Reuse the fictional Order Service when it fits.

`check_lesson_limits.py` prints hints about length, sentences and diagrams. The hints do not block a merge.

## Free

Decide for each topic: chapters and their names, depth, length, number of pages, examples, and whether a quiz, an exercise or an interview question is useful.

## Topic plan

Write the plan before the text. It has four lines and goes into the pull request:

1. **Reader question:** Which question does the reader want to answer? Also store it as `reader_question` in `topic.yml`.
2. **Chapters:** Which chapters answer it, in which order?
3. **Depth:** What is explained, what is only named, and what is left out?
4. **Deviation:** Which Should rule does not fit here, and why?

## Two formats

| Format | Use it when | In `topic.yml` |
|---|---|---|
| **Free form** (default) | one question can be answered on one or a few pages | `available_levels: []` and `reader_question` |
| **Levels** (optional) | a large topic needs separate steps from understanding to operation | `available_levels: [1, 2, ...]` |

A free-form topic has an `index.md`. It can have more Markdown pages in the same folder. The navigation finds them.

The level format is described in [LEARNING_DESIGN.md](LEARNING_DESIGN.md). Its lesson recipe and limits are recommendations. Quiz, exercise and interview files are optional in each level.

Existing topics stay as they are. Change the format only when you revise a topic anyway.
