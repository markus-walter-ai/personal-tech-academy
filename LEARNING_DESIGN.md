# Learning Design v3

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

Level 3 uses **What you will build** instead of **What it is**. The rest stays the same, and each step is a build step with command, expected output and cleanup.

### The step shape

Every step has the same five parts, in this order:

1. **Title as a question.** Example: "Why is a shared secret not enough?"
2. **Key idea.** One sentence in a `!!! tip "Key idea"` box. A reader who reads only the key ideas must get the full story of the lesson.
3. **Explanation.** At most 150 words of plain prose. Introduce at most 2 new terms, each in a definition box directly before its first use.
4. **One visual and one small example.** A diagram or a compact table, plus a concrete example with real values (a request, 3 to 10 lines of code or config, or a short scenario). Explain the visual in one or two sentences under it.
5. **Quick check.** One collapsible question (`??? question`) with a short answer.

Optional: one `!!! warning` box for the single most important limit or pitfall of this step. Never more than one.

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

### 4.6 Definitions without connection

Before: three definition boxes in a row, then a table.

After: definition boxes sit inside the step that needs them, at most two per step, and the prose explains how the terms relate.

## 5. Check questions

Questions test understanding, not memory of phrases. Use a mix:

- **Recall:** "What is the difference between X and Y?"
- **Explain:** "Why does X need Y?"
- **Predict:** "What happens when ...?" (with a concrete input)
- **Spot the mistake:** show a small wrong design or config and ask what is wrong.
- **Transfer:** apply the idea to a slightly different situation.

Rules: every answer follows from the page. Answers are hidden (`??? question`) and short (1 to 3 sentences). The YAML records (`assessment.yml`, `exercises.yml`, `interview-questions.yml`) stay canonical and keep their IDs. In-page questions may repeat their content in simpler form.

## 6. Visuals

- Mermaid is the default. Use a curated SVG (see VISUAL_DESIGN.md) only for key comparisons that need exact layout.
- Each diagram answers one question. Write that question as the caption in italics directly under the diagram.
- Use the same actor names in all diagrams and in the text.
- Prefer these diagram types: overview map (`flowchart LR`), sequence (`sequenceDiagram`), before/after (two small flowcharts or one SVG), state (`stateDiagram-v2`), comparison table.
- Introduce all boxes in the text before or directly after the diagram.

## 7. Depth per level

| Level | Name | The learner can ... |
|---|---|---|
| 1 | Awareness | explain what it is, why it exists, the main parts, and one simple example |
| 2 | Understanding | trace the full mechanism with real data, internal components, failures and alternatives |
| 3 | Implementation | build a small working example with setup, expected output and cleanup |
| 4 | Production | operate it: diagnose failures, collect evidence, mitigate and verify |
| 5 | Expertise | decide between alternatives with trade-offs, risks and tests |

Do not pull deeper material into a lower level. Link it as "Next level" or "Optional deep dive".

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

## 11. Feedback

After a lesson the learner notes: which step was unclear, which term or arrow confused him, which question he could not answer. Fix the source text. Do not only add more text.

## Mapping to requirement IDs

| v3 section | Requirement IDs |
|---|---|
| 2 Recipe, step shape | DID-01–03, DID-18–19, DID-29, DID-36 |
| 3 Hard limits | DID-21, DID-37 |
| 4 Anti-patterns | DID-04, DID-07, DID-38 |
| 5 Check questions | DID-08–10, DID-39 |
| 6 Visuals | DID-06, DID-24, DID-27 |
| 7 to 8 Depth and scope | DID-30, DID-32–35 |
| 9 Examples | DID-05, DID-26, DID-33 |
| 10 Review | DID-11, DID-15, DID-28, DID-31 |

## Reference lesson

[M2M Authentication Level 1](docs/security/iam/m2m-auth/levels/01-awareness/index.md) is the reference implementation of this recipe.
