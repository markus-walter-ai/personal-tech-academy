<!--
Optional format for large topics. CONTENT_RULES.md has priority; the limits below are recommendations.
Level page template (LEARNING_DESIGN.md v3). Replace every {{...}}. Delete these comments.
Limits: Level 1 at most 1,500 words of prose; at most 2 new terms per step; sentences at most 20 words;
one warning box per step at most; diagrams at most 7 nodes. Level 4 (Build): rename "What it is" to "What you will build"
and make every step a build step (command, expected output, explanation, cleanup).
Level 3 (Decide): rename "What it is" to "What you will decide"; Overview is a decision map (options and criteria);
one step per criterion or option; "Putting it together" holds a decision guide and a short example ADR;
check questions are scenario decisions with justification. See LEARNING_DESIGN.md section 7.
Levels and folders: 1 Understand (01-understand), 2 Trace (02-trace), 3 Decide (03-decide), 4 Build (04-build), 5 Operate (05-operate).
-->
# {{Topic}}: {{Level name: Understand, Trace, Decide, Build or Operate}}

## What it is

{{3 to 5 short sentences. What is it, in familiar words? Why does it exist? Where do you meet it in real systems? No acronyms, no fictional actors, no code.}}

!!! tip "Key idea"

    {{The whole topic in one sentence.}}

## Overview

{{One sentence that introduces the map.}}

```mermaid
flowchart LR
    A[{{Part 1}}] --> B[{{Part 2}}]
    B --> C[{{Part 3}}]
```

*{{The question this diagram answers, for example: "Which parts work together?"}}*

- **{{Part 1}}:** {{one sentence}}
- **{{Part 2}}:** {{one sentence}}
- **{{Part 3}}:** {{one sentence}}

**Your path through this lesson** ({{total}} minutes, no installation needed)

1. {{Step 1 title}} ({{n}} min)
2. {{Step 2 title}} ({{n}} min)
3. {{Step 3 title}} ({{n}} min)

{{One line: what you need to know before (or "nothing beyond general software development").}}

{{If the page uses an example: label it once here. Example: "Example used in this lesson: two services in a fictional online shop. Billing Service wants to read orders from Order Service."}}

## Step 1: {{Question-shaped title}}

!!! tip "Key idea"

    {{One sentence.}}

{{Explanation, at most 150 words. Short paragraphs. Place each definition box directly before the first sentence that needs it.}}

!!! note "Definition: {{Term}}"

    {{One or two plain sentences.}} **Example:** {{concrete example}}

{{Visual: a diagram or a compact table.}}

*{{The question this visual answers.}}* {{One or two sentences that explain the arrows or rows.}}

{{Small example with real values: a request, 3 to 10 lines of code or config, or a short scenario. Give every code block a title: ```http title="HTTP request: ..."```.}}

!!! warning "{{Optional: the one most important limit or pitfall}}"

    {{One or two sentences. Delete the box if there is no important limit.}}

??? question "Quick check: {{question}}"

    {{Short answer, 1 to 3 sentences.}}

## Step 2: {{Question-shaped title}}

{{Same shape as Step 1.}}

## Step 3: {{Question-shaped title}}

{{Same shape as Step 1.}}

## Putting it together

```mermaid
sequenceDiagram
    participant A as {{Actor A}}
    participant B as {{Actor B}}
    A->>B: {{action}}
    B-->>A: {{result}}
```

*{{The question this diagram answers.}}*

**You can now:**

- {{observable outcome 1}}
- {{observable outcome 2}}
- {{observable outcome 3}}

## Check your understanding

{{5 to 8 questions. Mix recall, explain, predict (with concrete input), spot the mistake, transfer. Every step's key idea is tested at least once. Every answer follows from this page.}}

??? question "1. {{Recall question}}"

    {{Answer.}}

??? question "2. {{Predict question with a concrete input}}"

    {{Answer.}}

??? question "3. {{Spot the mistake: small wrong design or config}}"

    {{Answer.}}

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [{{Level name}}](../{{NN-name}}/index.md): {{what it adds, one line}}
- {{Optional deep dives, one line each.}}

## Sources

Checked {{YYYY-MM-DD}}. {{Scope, for example: standards and official documentation; examples are not executed.}}

- [{{Source title}}]({{https://...}})
