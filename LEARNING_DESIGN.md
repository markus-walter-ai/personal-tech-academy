# Learning Design v3: the level format

> [CONTENT_RULES.md](CONTENT_RULES.md) has priority. This guide describes one optional format for large topics. Its recipe, limits and blocking findings are recommendations for work requested in a chat. The automated pilot still enforces them.

**v3 replaces all v2.x text.** It keeps what worked (orientation first, levels, reference system, generic before AWS, pre-commit review) and adds one fixed lesson recipe with hard limits. The DID IDs in REQUIREMENTS.md stay valid. If an older skill, template or note conflicts with this file, this file wins.

Why v3: the v2 rules were correct but abstract. Agents followed them literally and produced dense pages: many caveats, terms used before they were explained, too many technologies at Level 1, and repeated generic diagrams. v3 tells the author exactly what a lesson looks like.

## 1. The learner

An experienced software developer or architect who is new to this technology. Busy. Often reads on a phone or tablet. Wants to understand the idea quickly, then go deeper step by step, then test himself.

The learner should finish every step thinking: "I understand this, and I can explain it."

## 2. The lesson recipe

Every theory level page (`levels/NN-name/index.md`) follows this shape. Use `templates/level/index.md`.

| Part | Purpose | Shape |
|---|---|---|
| **What it is** | Answer "what is this and why should I care?" | 3 to 5 short sentences. Plain words, no acronyms, no fictional actors. Then a `Key idea` box with one sentence. |
| **Overview** | Show the big picture before any detail | One overview diagram (at most 7 boxes). One sentence per box. Then "Your path through this lesson": the numbered steps with minutes. |
| **Steps 1 to N** | Teach one idea per step | 3 to 6 steps. Each step uses the step shape below. |
| **Putting it together** | Connect the steps | One end-to-end diagram and a "You can now" list (3 to 5 items). |
| **Check your understanding** | Active recall and transfer | 5 to 8 questions with hidden answers. Mix the types in section 5. |
| **Next steps** | Show where to go | Practice, quiz, interview files, next level, optional deep dives. |
| **Sources** | Make claims checkable | Primary sources with date. Short. |

Level 3 (Decide) uses **What you will decide** instead of **What it is** (see section 7). Level 4 (Build) uses **What you will build**; each step is a build step with command, expected output and cleanup.

### The step shape

Every step has the same five parts, in this order:

1. **Title as a question.** Example: "Why is a shared secret not enough?"
2. **Key idea.** One sentence in a `!!! tip "Key idea"` box. A reader who reads only the key ideas must get the full story of the lesson.
3. **Explanation.** At most 150 words of plain prose. Introduce at most 2 new terms, each in a definition box directly before its first use.
4. **One visual and one minimal example.** A diagram or a compact table, plus a concrete example with real values (a request, 3 to 10 lines of code or config, or a short scenario). Explain the visual in one or two sentences under it. See the minimal-example rule below.
5. **Quick check.** One collapsible question (`??? question`) with a short answer.

Optional: one `!!! warning` box for the single most important limit or pitfall of this step. Never more than one.

### The minimal-example rule

Wherever possible and useful, show the real thing instead of describing it. Whenever a page names a concrete artifact, it shows a minimal, realistic instance of it:

| The text names ... | Show ... |
|---|---|
| a message or request | the HTTP request or response, shortened |
| a token, certificate or key | its decoded fields (for example from `openssl x509 -text` or a decoded JWT) |
| a policy, rule or permission | the policy document or permission table |
| a check or decision in code | the function, at most 15 lines, plus its result for two or three inputs |
| a configuration | the few lines that matter |
| a command | the command and its expected output |

Rules: keep it minimal (only the lines that teach the point), use placeholders for secrets, use the same names and values as the rest of the page, and state the result. Prefer examples that were actually generated or executed; say so in the sources when they were. A mention without an example is acceptable only for recognition items.

## 3. Hard limits

Treat a broken limit as a blocking review finding.

| Rule | Limit |
|---|---|
| Core reading path, Level 1 | at most 1,500 words of prose (code and tables not counted) |
| Core reading path, Level 2 to 5 | at most 2,500 words; split into units when more is needed |
| Sentence length | target 15 words, at most 20 |
| Paragraph length | at most 4 sentences |
| New terms per step | at most 2 |
| New terms per Level 1 page | at most 10 |
| Acronyms | expand at first use; if used only once, write the full words and drop the acronym |
| Forward references | none: never use a term that is explained later |
| Caveats | at most one warning box per step; one example label per page (see 4.1) |
| Diagram size | at most 7 nodes, labels at most 4 words |
| Provider detail (AWS) at Level 1 | at most one short optional box at the end, no configuration |
| Check questions | every step's key idea is tested at least once in "Check your understanding" |

## 4. Anti-patterns with real before/after examples

These examples come from earlier Academy pages. Do not repeat them.

### 4.1 Caveat overload

Before: "This is a fictional example, not a production design." ... "This is an illustrative header, not a usable credential." ... "This is a trade-off, not an automatic security guarantee." ... "This is a conceptual mapping, not a deployed system."

After: label the example **once** where it starts ("Example: two services in a fictional online shop"). Put real limits in the step's single warning box. Placeholders like `EXAMPLE_TOKEN` explain themselves.

### 4.2 Term before definition

Before: Step 2 says "issue a limited credential, a token", and "access token" is only defined three sections later.

After: the definition box for "Access token" stands directly before the first sentence that needs it.

### 4.3 Passing acronyms and names

Before: one paragraph introduces ECS, IAM, AWS Signature Version 4 (SigV4) and API Gateway at once, at Level 1.

After: Level 1 names at most one provider mechanism, in the optional box at the end. The rest moves to Level 2 or a deep dive.

### 4.4 Everything at once

Before: Level 1 of M2M authentication teaches API keys, OAuth Client Credentials, Bearer, JWT, opaque tokens, refresh tokens, mTLS, platform identity, Cognito, API Gateway, ECS task roles and SigV4.

After: Level 1 teaches the core mental model (identity, permission, secret, token, alternatives) and names the rest as "you will meet this in Level 2".

### 4.5 Generic diagrams

Before: four flowcharts with the same shape: "Application → Service → OK? → yes/no".

After: each diagram answers a different question, stated in its caption. Example: "Which credential goes where?" is a sequence diagram with two requests.

### 4.6 Abstract without artifact

Before: "The receiver maps the validated client identity to read permission." The reader never sees a certificate or the check.

After: show the decoded certificate (issuer, subject, alternative name, validity, key usage) and the 12-line `authorize()` function with its results: 200 for `GET /orders/42`, 403 for `DELETE`.

### 4.7 Definitions without connection

Before: three definition boxes in a row, then a table.

After: definition boxes sit inside the step that needs them, at most two per step, and the prose explains how the terms relate.

## 5. Check questions

Questions test understanding, not memory of phrases. Use a mix:

- **Recall:** "What is the difference between X and Y?"
- **Explain:** "Why does X need Y?"
- **Predict:** "What happens when ...?" (with a concrete input)
- **Spot the mistake:** show a small wrong design or config and ask what is wrong.
- **Transfer:** apply the idea to a slightly different situation.

Rules: every answer follows from the page. The knowledge engine collects all check questions, quiz, interview and exercise records of a topic on a generated page `questions.md` ("All questions") for self-testing; write questions so they also make sense there, out of context. Answers are hidden (`??? question`) and short (1 to 3 sentences). The YAML records (`assessment.yml`, `exercises.yml`, `interview-questions.yml`) stay canonical and keep their IDs. In-page questions may repeat their content in simpler form.

## 6. Visuals

Diagrams carry much of the teaching. These rules make them readable on a phone and consistent across all topics. `scripts/check_lesson_limits.py` checks the countable ones.

### Diagram toolbox

Pick the type by the question the diagram answers:

| Question | Diagram type | Mermaid |
|---|---|---|
| What are the parts? | map | `flowchart TD` (or `LR` with at most 3 nodes) |
| Who sends what, in which order? | sequence | `sequenceDiagram` |
| What changes with the new idea? | before/after | two small flowcharts, or one curated SVG |
| Which option fits? | decision tree | `flowchart TD` with `{question}` nodes |
| Which states exist? | state | `stateDiagram-v2` |
| What happens over time? | timeline | `sequenceDiagram` or a table |
| How do options compare? | comparison matrix | table with at most 4 columns |

### Rules

1. **One question per diagram.** Write it as the italic caption directly under the diagram, then explain it in one or two sentences.
2. **Fixed roles and colors.** Use the class names from `templates/diagrams/mermaid-classes.md` in flowcharts: `caller` (orange), `service` (blue), `authority` (purple), `infra` (grey), `fail` (red), `ok` (green). Never use color as the only signal; the label says it too.
3. **Fixed names.** The same actor has the same name in every diagram and in the text of all levels.
4. **Phone first.** A left-to-right flowchart has at most 3 nodes; otherwise use top-down. Any flowchart has at most 7 nodes. A sequence has at most 3 participants and 8 messages, numbered in the label when order matters. Tables have at most 4 columns.
5. **Show failure.** Mark failure paths: `alt` blocks in sequences, the `fail` class in flowcharts.
6. **Grow, do not restart.** When steps build on each other, reuse the previous diagram and add the new part, marked with a class or the label "new".
7. **Short labels.** At most 4 words per node; no sentences inside boxes.
8. **Code is a visual too.** At most 15 lines per block, with the expected output right after it. Comment only the lines that matter. Every code block has a title that says what it is and what it shows, for example ```` ```http title="HTTP request: create an order with an idempotency key" ````. Introduce it with one sentence when the context is not obvious. A reader who skips the prose must still know whether the block is a request, a command, a file, a decoded token or output.

### Page components

Use the same component for the same purpose everywhere:

| Purpose | Markdown |
|---|---|
| Key idea of the page or step | `!!! tip "Key idea"` |
| New term | `!!! note "Definition: Term"` |
| Link to a technology subtopic | `!!! abstract "Deep dive: Title"` with one sentence and the link |
| The one pitfall of a step | `!!! warning "..."` |
| Optional provider or tool detail | content tabs (`=== "Generic"` / `=== "AWS"`) or `!!! info "Optional: ..."` |
| Check question | `??? question "..."` |

## 7. Levels and learning path

Each level answers one question and ends with something the learner can **do**. The levels are not a strict staircase. After Level 2 the path branches: an architect goes straight to **Decide**; **Build** and **Operate** are chosen per topic.

```mermaid
flowchart LR
    L0[0 Map] --> L1[1 Understand] --> L2[2 Trace]
    L2 --> L3[3 Decide]
    L2 --> L4[4 Build] --> L5[5 Operate]
    L5 -.->|deepens| L3
```

| Level | Name (folder) | Guiding question | The learner can ... | Check question type |
|---|---|---|---|---|
| 0 | Map (topic page `index.md`) | What is it and where does it fit? | say in two sentences what it is for, and name the alternatives | none, or one orientation question |
| 1 | Understand (`01-understand`) | How does it work in principle? | explain the mental model to a colleague at a whiteboard | explain, recall |
| 2 | Trace (`02-trace`) | What exactly happens, also when it fails? | trace a flow step by step with real data and predict failures | predict with concrete input |
| 3 | Decide (`03-decide`) | When do I use it, and when not? | justify an architecture decision with alternatives, trade-offs and risks | decide in a scenario and justify |
| 4 | Build (`04-build`) | How do I use it? | set up a small working example with expected output and cleanup | task with expected result |
| 5 | Operate (`05-operate`) | How do I keep it running? | diagnose failures, observe, secure, estimate cost | diagnose a given symptom |

Rules:

- **Level 0 is the topic page.** It holds the map, so Level 1 can focus on one mental model and does not repeat the overview.
- **Prerequisites:** 1 needs 0, 2 needs 1, **3 needs 2**, 4 needs 2, 5 needs 4. The knowledge engine enforces this path (`available_levels` may be `[1, 2, 3]` or `[1, 2, 4]`).
- **Decide has two depths.** The core of Level 3 needs only Level 2. If Level 5 exists, Level 3 adds an optional section "With operations experience": running cost, real failure patterns, team effort. Many architecture mistakes come from underestimating operations.
- **Interview marker:** Level 2 prepares for "Explain how X works". Level 3 prepares for "How would you decide between X and Y?". State the matching interview question in each level's `interview-questions.yml`.
- Do not pull deeper material into a lower level. Link it as "Next level" or "Optional deep dive".
- Record IDs carry the level number (`<topic>-l3-...`). The renumbering on 2026-12-12 mapped old Level 3 to 4, old 4 to 5 and old 5 to 3.

### Overview topics and technology topics

There are two kinds of topics. Each explanation lives in exactly one of them.

| Kind | Example | Levels | Answers |
|---|---|---|---|
| **Overview topic** (`level_model: overview`) | M2M Authentication | Map, 1 Understand, 3 Decide | What is the problem, which solutions exist, when do I use which? |
| **Technology topic** (default, `level_model: full`) | Shared secrets, Token validation, Mutual TLS | 1 to 5, as useful | How does this one solution work, and how do I build and run it? |

Rules:

- The technologies of an overview topic are its subtopics. Each has its own levels.
- The overview topic has no Trace, Build or Operate level. Its **Decide** level lists the subtopics' Level 2 as prerequisites (`prerequisites: [{topic_id: <subtopic>, min_level: 2, for_level: 3}]`).
- Decide of an overview topic contains three things no single technology can hold: the **comparison** (the same request with each technology), the **combinations** (for example platform identity to obtain a token) and **cross-cutting operations** (rules that apply to all technologies), the last one as a short unit.
- A level links to a subtopic with a `Deep dive` box instead of repeating its explanation.
- Start a new subject as an overview topic when it has two or more competing technologies; otherwise as one technology topic.

### Level 3 recipe: Decide

Level 3 uses the same recipe with different content:

| Part | Content |
|---|---|
| **What you will decide** | The decision in one sentence, for example "Token, mTLS or platform identity for service-to-service calls?" Plus a key-idea box. |
| **Overview** | A decision map: the options and the 3 to 5 criteria that separate them. Numbered path. |
| **Steps** | One step per criterion or option: when it fits, when not, cost and risk, with a small scenario. Same step shape (key idea, visual, example, quick check). |
| **Putting it together** | A decision guide (table or flowchart) and a short example ADR (context, options, decision, consequences). |
| **Check your understanding** | 5 to 8 scenario questions: "Team X has constraints Y. What do you choose and why?" Answers name the option and the deciding trade-off. |

The learner's own goals choose the branch. See `target_path` in `profile/learning-goals.yml`.

## 8. Scope before writing

Before writing, list the candidate ideas and sort them:

- **Essential:** taught in a step with key idea, visual, example and check.
- **Recognition:** named once with a one-line meaning, often in the overview or "Next steps".
- **Deferred:** belongs to a later level or another topic.

A Level 1 page has 3 to 6 essentials. If you find more, move them down.

## 9. Examples and the reference system

Use the fictional Order Service (`docs/reference-system/index.md`) when it fits. Keep the same actors and values through the whole page. For architecture concepts show the generic example first, then the AWS example (DID-26). At Level 1 the AWS part is optional and short.

## 10. Review

Run the existing gate (verify-learning-content, receipt, CI). In addition, check the page with these three tests:

1. **Key idea test:** read only the `Key idea` boxes in order. Do they tell the whole story?
2. **Cold-start test:** read only "What it is" and "Overview". Can you say what it is, why it matters, the main parts and the next step?
3. **Limits test:** check every limit in section 3. Count words, terms per step and warning boxes.

Report what you counted. A self-review is not a learner test; never claim one.

## 11. Study aids on the site

The site adds these automatically; authors only follow the recipe:

- **Summary:** the knowledge engine puts the key-idea boxes of a level page into a collapsed "Summary" box under the title. This is why every key idea must stand on its own.
- **Glossary:** the engine collects every `Definition:` box into one Glossary page, grouped by term, with a link to where it is taught.
- **All questions:** one generated page per topic (section 5).
- **Review mode:** a button hides everything except headings, key ideas, the summary and questions.
- **Self-check:** under each answer the reader marks "I knew it" or "Repeat later"; a counter shows progress, and "Only questions to repeat" hides known ones. Marks stay in the reader's browser (localStorage) and are never sent anywhere.

## 12. Feedback

After a lesson the learner notes: which step was unclear, which term or arrow confused him, which question he could not answer. Fix the source text. Do not only add more text.

## Mapping to requirement IDs

| v3 section | Requirement IDs |
|---|---|
| 2 Recipe, step shape | DID-01–03, DID-18–19, DID-29, DID-36 |
| 3 Hard limits | DID-21, DID-37 |
| 4 Anti-patterns | DID-04, DID-07, DID-38, DID-43 |
| 5 Check questions | DID-08–10, DID-39 |
| 6 Visuals | DID-06, DID-24, DID-27, DID-41 |
| 7 Levels, path and topic kinds | KNO-03, DID-40, DID-42 |
| 8 Scope | DID-30, DID-32–35 |
| 9 Examples | DID-05, DID-26, DID-33 |
| 10 Review | DID-11, DID-15, DID-28, DID-31 |
| 11 Study aids | DID-08, DID-44 |

## Reference lesson

[M2M Authentication Level 1](docs/security/iam/m2m-auth/levels/01-understand/index.md) is the reference implementation of this recipe.
