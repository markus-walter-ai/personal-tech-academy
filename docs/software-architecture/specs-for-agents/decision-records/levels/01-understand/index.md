# Architecture Decision Records: Understand

## What it is

Teams make technical decisions every week. After a year, few people remember the reasons. Then someone reverses a good decision or defends an outdated one. A short record prevents this. It describes one decision: the situation, the choice and the effects. It takes about one page and lies next to the code.

!!! tip "Key idea"

    A decision record keeps the reason, so that later readers can judge whether it still holds.

## Overview

A record is one step in a numbered history.

```mermaid
flowchart TD
    Q[Open question] --> P[Proposed record]
    P --> A[Accepted record]
    A --> S[Replaced by<br/>a new record]
    class P authority
    class A ok
    class S infra
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*How does a record live?* The team discusses it, accepts it and may replace it later. The old record stays.

**Your path through this lesson** (15 minutes, no installation needed)

1. Which decisions deserve a record? (4 min)
2. What does a good record contain? (6 min)
3. What happens when a decision changes? (5 min)

You need nothing beyond general software development.

**Example used in this lesson:** a fictional online shop. The *Order Service* must tell the *Mail Service* about new orders.

## Step 1: Which decisions deserve a record?

!!! tip "Key idea"

    Record a decision when it is hard to reverse or affects more than one part.

!!! note "Definition: Architecture decision record (ADR)"

    An ADR is a short document about one architecture decision, with its reason and its consequences.

| Decision | Record it? | Reason |
|---|---|---|
| Events or direct calls between services | yes | affects all services |
| Database for orders | yes | expensive to change |
| Name of a local variable | no | easy to change |
| One exception to a shared rule | yes | others will ask why |

*When is a record worth the time?* When a wrong change later would cost much more than one page.

??? question "Quick check: The team chooses a text editor theme. Do you write an ADR?"

    No. It is easy to change and does not affect the system.

## Step 2: What does a good record contain?

!!! tip "Key idea"

    A good record names the situation, the real options, the choice and also its disadvantages.

```markdown title="File: docs/adr/0007-events-for-new-orders.md"
# 0007: Use events to announce new orders
Status: accepted, 2026-12-27

### Context
The mail provider sometimes answers after 20 seconds.
Customers must not wait for it.

### Options
1. The Order Service calls the Mail Service directly.
2. The Order Service sends an event to a queue.

### Decision
We use option 2. A slow mail provider then does not delay orders.
```

```markdown title="Same file, last part: the consequences"
### Consequences
+ Orders work even when the Mail Service is down.
- We must run a queue and watch it.
- A mail can arrive twice, so the Mail Service must detect repeats.
```

| Part | Question |
|---|---|
| Context | Which facts forced a decision? |
| Options | What else was possible? |
| Decision | What do we do? |
| Consequences | What becomes easier, and what harder? |

*What does each part answer?* The first classic template by Michael Nygard has no options part. The MADR template adds it.

!!! warning "Do not hide the disadvantages"

    A record with only advantages reads like advertising. Later readers then cannot judge whether the decision still fits.

??? question "Quick check: Which line of the example warns the Mail Service team?"

    The consequence that a mail can arrive twice. The Mail Service must detect repeats.

## Step 3: What happens when a decision changes?

!!! tip "Key idea"

    Do not rewrite an accepted record. Write a new one and mark the old one as superseded.

!!! note "Definition: Superseded"

    A superseded record no longer applies, because a newer record replaces it. It names the newer record.

A year later, the shop also needs the full order history. The queue deletes messages after reading. So the team writes record 0015.

```markdown title="Two records: the old one points to the new one"
# 0007: Use events to announce new orders
Status: superseded by 0015

# 0015: Use an event stream for order events
Status: accepted, 2027-11-02
Supersedes: 0007
```

| Reader asks | Answer |
|---|---|
| What applies today? | the accepted record 0015 |
| What applied before, and why? | record 0007 |

*Why keep the old record?* It explains older code and shows which facts have changed.

Agents need this mark too. Without it, an agent may follow the old decision. List the records in the agent's entry file, and keep the status in the first lines.

??? question "Quick check: Why not simply delete record 0007?"

    Then nobody knows why the queue existed. The team might repeat the same discussion.

## Putting it together

```mermaid
sequenceDiagram
    participant D as Developer
    participant A as Coding agent
    participant R as Records
    D->>A: Call the Mail Service directly
    A->>R: read accepted records
    R-->>A: 0007: use events
    A-->>D: this contradicts 0007
    D->>R: propose a new record or keep 0007
```

*How does a record protect the design?* It makes the conflict visible. A person then decides again, with the old reasons at hand.

**You can now:**

- choose which decisions need a record
- write a one-page record with options and disadvantages
- replace a record without losing the history

## Check your understanding

??? question "1. Which four parts does the example record contain?"

    Context, options, decision and consequences.

??? question "2. Why must a record name disadvantages?"

    Later readers need them to judge whether the decision still fits.

??? question "3. Predict: a record is rewritten each time the team changes its mind. What is lost?"

    The earlier reasons. Nobody can see what applied when older code was written.

??? question "4. Spot the mistake: 'ADR 9: Use a queue. Context: queues are modern.'"

    The context names no fact that forces a decision. It should describe the problem, for example a slow mail provider.

??? question "5. An agent finds records 0007 and 0015 about the same question. Which one applies?"

    Record 0015. Record 0007 has the status superseded.

??? question "6. Transfer: one service may skip a shared security rule. Do you need a record?"

    Yes. The exception affects others and needs a reason, an owner and a review date.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- See a record in use: [Decide](../../../levels/03-decide/index.md) of the overview topic
- Queues, events and streams: [Event-driven architecture](../../../../event-driven-architecture/index.md)

## Sources

Checked 2026-12-27. Dates and records are fictional.

- [ADR organization: definitions](https://adr.github.io/)
- [Michael Nygard: Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- [MADR template 4.0.0](https://adr.github.io/madr/)
