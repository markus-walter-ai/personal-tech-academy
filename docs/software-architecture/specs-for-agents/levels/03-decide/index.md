# Specs and Knowledge for AI Agents: Decide

## What you will decide

You know the four kinds of knowledge. Now you decide how your team stores them. Which facts are worth writing? What is central, and what stays with a component? Do you need one repository or several? Which tool helps, and how do you keep the files true? At the end you record the choice in a short decision record.

!!! tip "Key idea"

    Start with few files in the simplest place that everyone can read. Add structure only when a real problem appears.

## Overview

Answer five questions in this order. Each answer limits the next one.

```mermaid
flowchart TD
    Q1[1. What is worth<br/>writing?] --> Q2[2. Central or<br/>local?]
    Q2 --> Q3[3. One repository<br/>or several?]
    Q3 --> Q4[4. Which tool?]
    Q4 --> Q5[5. How does it<br/>stay true?]
    Q5 --> R[Decision record]
    class R ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*In which order do you decide?* First the content, then the place, then the tool, then the checks.

**Your path through this lesson** (35 minutes, no installation needed)

1. What is worth writing down? (7 min)
2. What is central, and what stays local? (7 min)
3. Do you need one repository or several? (7 min)
4. Which spec tool fits? (7 min)
5. How do you keep the knowledge true? (7 min)

**Before this level** read [Level 1](../01-understand/index.md) and Level 1 of the four subtopics.

**Example used in this lesson:** the fictional online shop with an *Order Service* and a *Mail Service*.

## Step 1: What is worth writing down?

!!! tip "Key idea"

    Write what a reader cannot see in the code and what would be expensive to get wrong.

Every file costs work, because someone must keep it correct. So write less, but write the important facts.

| Fact | Write it? | Reason |
|---|---|---|
| Orders have at most 100 items | yes | the reason is outside the code |
| Confirmation within 60 seconds | yes | it is a target, not a behavior |
| Names of all classes | no | the code shows them |
| Request fields of the API | yes, as a contract | a tool can check it |

*Which facts earn a file?* Reasons, targets, limits and agreements between teams.

??? question "Quick check: Should you document each function of the Order Service by hand?"

    No. The code shows the functions, and a copy becomes outdated. Document the requirements and the contract.

## Step 2: What is central, and what stays local?

!!! tip "Key idea"

    A fact is central when it affects more than one component. Everything else stays next to its component.

| Knowledge | Central | Local |
|---|---|---|
| Requirements | PROD-042: mail within 60 s | ORD-007: event within 1 s |
| Architecture | system context, shared rules | inner parts of one service |
| Decisions | "we use events between services" | "we use this library" |
| Contracts | if many teams share them | if one service owns the API |

*Who is affected?* If only one team must react to a change, keep the fact local.

A local file links to the central one. It may add detail. It may break a central rule only with a recorded exception.

!!! warning "Do not make everything central"

    A central file needs agreement from many people. Local facts in a central place are updated late or never.

??? question "Quick check: The Mail Service retries three times. Central or local?"

    Local. Only the Mail Service team changes it. It becomes central when all services must follow the same retry rule.

## Step 3: Do you need one repository or several?

!!! tip "Key idea"

    Let team and release boundaries choose the repositories. Shared specs alone are no reason to merge them.

!!! note "Definition: Monorepo"

    A monorepo is one repository that holds several components, often with their shared documents.

| Situation | Better choice | Reason |
|---|---|---|
| New product, one or two teams | monorepo | one change can update spec and code |
| Many teams, separate releases | several repositories | teams stay independent |
| Different access rights | several repositories | rights are set per repository |
| Existing repositories, shared rules | add one spec repository | no migration needed |

*Which structure fits?* Start from how your teams work today.

With several repositories, the structure can look like this:

```text title="Folders: a central spec repository and one component"
product-specs/          central
  requirements/         PROD-042
  architecture/
  adr/
order-service/          one component
  AGENTS.md             links to product-specs
  specs/                ORD-007
  contracts/
  src/
```

A monorepo uses the same parts as folders. Its weak point is size: builds and access rules need more care.

??? question "Quick check: Eight teams own eight repositories. They need shared requirements. Do they need a monorepo?"

    No. One added spec repository is enough. The teams keep their code and releases.

## Step 4: Which spec tool fits?

!!! tip "Key idea"

    The files matter more than the tool. Choose a tool that fits your work, and keep plain Markdown that you can move.

You can start without a tool. A tool adds commands that guide an agent from requirement to code.

| Option | Fits when | Watch out |
|---|---|---|
| Plain Markdown | you want to start today | you must keep the order yourself |
| OpenSpec | you change an existing system | its shared store feature is still beta |
| GitHub Spec Kit | you build new features step by step | more files per feature |
| Kiro | you want specs inside the editor | tied to one product |

*Which tool fits which work?* The main difference is changing an existing system or adding a new feature.

These tools are young and change often. The deep dive shows their common flow.

!!! abstract "Deep dive: Spec-driven development"

    [Level 1](../../spec-driven-development/levels/01-understand/index.md) shows the four stages that these tools share.

??? question "Quick check: A team improves a ten-year-old system. Which option do you test first?"

    OpenSpec or plain Markdown. Both describe the current behavior and each change to it.

## Step 5: How do you keep the knowledge true?

!!! tip "Key idea"

    Change knowledge and code in the same review, and let a machine check everything it can check.

Text becomes outdated silently. A failing check does not. So turn rules into checks where possible.

| Knowledge | Automatic check |
|---|---|
| Contract | compare requests and responses with it |
| Requirement ID | each product ID has a component part |
| Time limit | load test with the target value |
| Decision | person in the review |

*Who notices an outdated fact?* For the first three rows a machine, for the last one a person.

This small check finds product requirements that no component fulfills:

```python title="Python: find product requirements without a component"
import re

product = "PROD-042: confirmation\nPROD-043: cancel an order"
components = "ORD-007 Fulfills: PROD-042\nMAIL-003 Fulfills: PROD-042"

wanted = set(re.findall(r"^(PROD-\d+):", product, re.M))
covered = set(re.findall(r"Fulfills: (PROD-\d+)", components))
print("Not covered:", sorted(wanted - covered))
```

```text title="Output of the check"
Not covered: ['PROD-043']
```

??? question "Quick check: Why change the spec and the code in the same review?"

    The reviewer sees both together. No version exists in which one of them is already outdated.

## Putting it together

| Your situation | Start with |
|---|---|
| One small team, new product | monorepo, plain Markdown, `AGENTS.md` |
| Existing system, few teams | local `specs/` per component, then OpenSpec |
| Many teams, shared rules | add a central spec repository, link by ID |
| Strict proof needed by law | keep the official requirements tool, link its IDs |

```markdown title="File: adr/0012-central-spec-repository.md"
# 0012: Central spec repository for product requirements
Status: accepted, 2026-12-27
Context: Eight teams release on their own. Product rules exist in five copies.
Options: (a) monorepo, (b) central spec repository, (c) wiki.
Decision: (b). Components link product IDs with "Fulfills".
Consequences: Teams keep their repositories. A change of a product rule
needs two reviews. The pipeline reports product IDs without a component.
```

*What does the record keep?* The situation, the options and the price of the choice.

**You can now:**

- decide which facts deserve a file
- separate central from local knowledge
- choose between a monorepo and a central spec repository
- choose a tool without depending on it
- name a check for each kind of knowledge

## Check your understanding

??? question "1. A startup has four developers and one product. Which structure do you choose, and why?"

    A monorepo with plain Markdown. One review can change spec and code, and there are no team boundaries to protect.

??? question "2. A bank allows only two people to read the payment code. Does a monorepo fit?"

    Usually not. Access rights are set per repository, so separate repositories fit better.

??? question "3. Spot the mistake: 'Each service copies the product requirements into its own folder.'"

    The copies will differ soon. Link the product ID and write only the component's own part.

??? question "4. A central rule says 'events between services'. One service needs a direct call. What do you do?"

    Record a justified exception as a decision. Do not break the rule silently.

??? question "5. Your spec tool is discontinued. What protects you?"

    Plain Markdown files with stable IDs. You can keep them and use another tool.

??? question "6. Predict: the check prints `Not covered: ['PROD-043']`. What do you do next?"

    Find the component that should cancel orders. Add its requirement with `Fulfills: PROD-043`, or drop the product requirement.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- For many repositories, a software catalog such as Backstage lists components, owners and documents.
- Back to the [topic page](../../index.md).

## Sources

Checked 2026-12-27. The Python check was executed. The comparison is a judgment based on these sources, not a measurement.

- [OpenSpec repository, including stores (beta)](https://github.com/Fission-AI/OpenSpec)
- [GitHub Spec Kit repository](https://github.com/github/spec-kit)
- [AGENTS.md format](https://agents.md/)
- [ADR organization](https://adr.github.io/)
