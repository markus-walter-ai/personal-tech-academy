# Spec-Driven Development: Understand

## What it is

Spec-driven development starts with a written description of the wanted behavior. The team reviews this text before code exists. Then a developer or an AI program builds against it. The method matters more today, because AI can write a lot of code quickly. A wrong assumption then spreads quickly too.

!!! tip "Key idea"

    Agree on the wanted behavior in clear sentences first. Then build and check against the same sentences.

## Overview

The work passes through four stages. A person can stop it after each one.

```mermaid
flowchart TD
    S[Specify] --> P[Plan]
    P --> T[Tasks]
    T --> I[Implement]
    class S,P authority
    class I service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
```

*What happens in which order?* First the behavior, then the technical approach, then small steps, then code.

- **Specify:** what must the system do, and for whom?
- **Plan:** which technical approach fits?
- **Tasks:** which small steps lead there?
- **Implement:** write the code and check it against the specification.

**Your path through this lesson** (20 minutes, no installation needed)

1. What goes wrong without a spec? (4 min)
2. How do you write a requirement that can be tested? (6 min)
3. How do you write limits and quality targets? (5 min)
4. How do you change an existing system? (5 min)

You need nothing beyond general software development.

**Example used in this lesson:** the *Order Service* of a fictional online shop. Customers want to cancel orders.

## Step 1: What goes wrong without a spec?

!!! tip "Key idea"

    A short request leaves gaps. The builder fills them with guesses, and you see the guesses only in the code.

You write: "Add order cancellation." That sounds clear, but it leaves many questions open.

| Open question | Possible guess |
|---|---|
| Can a shipped order be cancelled? | yes |
| Who may cancel? | anyone with the order number |
| What happens to the payment? | nothing |

*Which guesses hide in one sentence?* Each guess is possible, and each one is wrong for the shop.

An AI coding agent rarely stops for such questions. It produces complete code that looks right. You find the mistake late, in a review of many files.

??? question "Quick check: Why is a wrong guess cheaper to fix in the spec?"

    In the spec you change one sentence. In the code you change logic, tests and perhaps stored data.

## Step 2: How do you write a requirement that can be tested?

!!! tip "Key idea"

    Name the trigger, the system and the result. If you cannot test the sentence, rewrite it.

!!! note "Definition: Functional requirement"

    A functional requirement describes one behavior of the system. **Example:** what happens when a customer cancels an order.

!!! note "Definition: EARS"

    EARS (Easy Approach to Requirements Syntax) is a small set of sentence patterns for requirements. Keywords such as *When*, *While* and *If* show the condition.

```markdown title="File: specs/cancel-order.md (functional requirements)"
ORD-011: When the customer cancels an order that is not shipped,
the Order Service shall set its status to `cancelled`.

ORD-012: If the order is already shipped, then the Order Service
shall reject the cancellation with status 409.
```

| Weak | Testable |
|---|---|
| Cancellation should be user-friendly. | When the customer cancels, the status is `cancelled`. |
| Handle shipped orders correctly. | If shipped, then reject with status 409. |

*What makes the right side better?* You can write a test for it without asking anyone.

??? question "Quick check: Rewrite 'The system should react to failed payments' with If and then."

    For example: "If the payment fails, then the Order Service shall set the order status to `payment_failed`."

## Step 3: How do you write limits and quality targets?

!!! tip "Key idea"

    A quality target needs a number, a condition and a way to measure it.

!!! note "Definition: Non-functional requirement"

    A non-functional requirement describes how well the system must work. It covers speed, security, availability or limits.

"The service must be fast" cannot fail a test. The next version can.

```markdown title="File: specs/cancel-order.md (quality target and limit)"
NFR-012: 95 % of cancellations finish within 300 ms
at 50 requests per second. Checked by: load test `cancel`.

LIM-003: At most 100 items per order.
Reason: the warehouse system accepts no more.
Above the limit: reject with status 422.
```

| Part | NFR-012 |
|---|---|
| Number | 95 % within 300 ms |
| Condition | 50 requests per second |
| Measured by | load test `cancel` |

*Which parts make a target useful?* Without the condition, nobody knows which load the test must use.

A limit also needs its reason and the behavior above it. Otherwise someone will remove it later.

??? question "Quick check: What is missing in 'Answers arrive within 300 ms'?"

    The share of requests, the load and the way to measure it.

## Step 4: How do you change an existing system?

!!! tip "Key idea"

    Keep the current truth and the proposed change apart. Merge them when the change is built.

Most work changes a system that already exists. Then you need two texts: the behavior today and the change.

The open tool OpenSpec uses this structure:

```text title="Folders: current truth and one open change (OpenSpec)"
openspec/
  specs/                  valid today
  changes/
    cancel-order/
      proposal.md         why and what
      specs/              changed requirements
      design.md           technical approach
      tasks.md            checklist
```

```mermaid
flowchart TD
    C[Open change] --> R{Person reviews}
    R -->|rejected| C
    R -->|accepted| B[Build and check]
    B --> S[Update current specs]
    class R authority
    class S ok
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*When does the change become the truth?* Only after review, build and check.

Other tools use the same stages with other file names. GitHub Spec Kit has the commands specify, plan, tasks and implement. Kiro writes requirements, design and tasks files.

!!! warning "A spec does not prove the code"

    An agent can misread a clear requirement. You still need tests that check the behavior.

??? question "Quick check: Why not write the change directly into the current specs?"

    Readers would believe that the behavior already exists. The review could also reject it.

## Putting it together

```mermaid
sequenceDiagram
    participant P as Person
    participant A as Coding agent
    participant S as Spec files
    P->>A: Add order cancellation
    A->>S: draft ORD-011 and ORD-012
    P->>S: correct and approve
    A->>A: plan, tasks, code, tests
    A-->>P: test results per requirement ID
```

*Where does the person decide?* In the spec, before the code exists. The tests report against the same IDs.

**You can now:**

- name the four stages and the review points between them
- write a testable requirement with a trigger and a result
- write a quality target with number, condition and measurement
- keep current behavior and proposed changes apart

## Check your understanding

??? question "1. What is reviewed first in spec-driven development?"

    The wanted behavior, as text. The code comes later and is checked against it.

??? question "2. Why does the method matter more with coding agents?"

    An agent builds quickly and fills gaps with guesses. A reviewed spec removes gaps before code exists.

??? question "3. Predict: a customer cancels a shipped order. What do the example requirements demand?"

    ORD-012 applies. The Order Service rejects the cancellation with status 409.

??? question "4. Spot the mistake: 'NFR-020: The shop must always be available.'"

    It has no number, no condition and no measurement. For example, name a monthly availability and how you measure it.

??? question "5. What is the difference between a functional and a non-functional requirement?"

    The first describes a behavior. The second describes how well the system works, for example how fast.

??? question "6. Transfer: your team fixes a typo in a text. Do you need all four stages?"

    No. The risk is small and nothing is unclear. Use the full path when a wrong guess would be expensive.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: [API contracts](../../../api-contracts/index.md) describe how two parts talk.
- Choose a tool in [Decide](../../../levels/03-decide/index.md) of the overview topic.

## Sources

Checked 2026-12-27. Requirements and numbers are fictional.

- [EARS patterns by Alistair Mavin](https://alistairmavin.com/ears/)
- [OpenSpec repository](https://github.com/Fission-AI/OpenSpec)
- [GitHub Spec Kit repository](https://github.com/github/spec-kit)
- [Kiro documentation: specs](https://kiro.dev/docs/specs/)
