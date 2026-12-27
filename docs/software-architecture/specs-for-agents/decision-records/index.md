# Architecture Decision Records

**The question of this page:** How do I record a technical decision so that it still helps in two years?

Teams make technical decisions every week. After a year, few people remember the reasons. Then someone removes a good solution, or everyone keeps an old rule that nobody needs any more. A short text prevents both.

!!! tip "Key idea"

    Write down the reason, not only the result. Later readers can then check whether the reason still exists.

!!! note "Definition: Architecture decision record (ADR)"

    An ADR is a short document about one architecture decision, with its reason and its consequences. It is a text file next to the code.

## A complete example

The example comes from a fictional online shop. Its *Order Service* must tell a *Mail Service* about each new order.

```markdown title="File: docs/adr/0007-events-for-new-orders.md"
# 0007: Use a queue to announce new orders
Status: accepted, 2026-12-27
Context: The mail provider sometimes answers after 20 seconds.
Customers must not wait for it.
Options: (1) call the Mail Service directly, (2) send a message to a queue.
Decision: Option 2. A slow mail provider then does not delay orders.
Consequences:
+ Orders work even when the Mail Service is down.
- We must run a queue and watch it.
- A mail can arrive twice, so the Mail Service must detect repeats.
Review when: the mail provider guarantees answers within 1 second.
```

Each part helps a later reader:

| Part | Question it answers |
|---|---|
| Context | Which facts forced a decision? |
| Options | What else was possible? |
| Decision | What do we do, and for which reason? |
| Consequences | What becomes easier, and what harder? |
| Review when | Which fact would change the decision? |

Name real disadvantages. A record that lists only advantages reads like advertising, and nobody can judge it later.

## Why "Review when" matters

Many technical rules exist because of a limit: an old library, a slow partner, a missing feature. When the limit disappears, the rule often stays. Nobody dares to remove it, because nobody knows where it came from.

| Written rule | Two years later |
|---|---|
| "Orders have at most 100 items." | Nobody knows why. The rule stays forever. |
| "At most 100 items, because the warehouse system accepts no more. Review when it is replaced." | The system was replaced. The team checks the rule and can remove it. |

"Review when" is an addition on this page. The common ADR templates do not have a part with this name.

## When is a record worth it?

Write one when the decision is hard to reverse, affects more than one part, or breaks a shared rule.

| Decision | Record? |
|---|---|
| Queue or direct call between services | yes, it affects several services |
| Database for orders | yes, it is expensive to change |
| One service may skip a shared rule | yes, others will ask why |
| Name of a local variable | no, it is easy to change |

If you hesitate, ask: would a new colleague ask "why did you do it like this?" Then five lines are worth it.

## When the decision changes

Do not rewrite an accepted record. Write a new one and connect both. The old text explains why older code looks the way it does.

```mermaid
flowchart TD
    A[0007 accepted] -->|new fact| B[0015 proposed]
    B -->|team agrees| C[0015 accepted]
    C --> D[0007 superseded<br/>by 0015]
    class A,C ok
    class B authority
    class D infra
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*What happens to the old record?* It stays. Only its status changes to "superseded" and names the new record.

## Records and AI agents

A coding agent that reads the records can notice a conflict before it changes the code. Three things help it:

- Link the folder in `AGENTS.md` and say that accepted decisions apply.
- Keep the status in the first lines. Otherwise the agent may follow an outdated record.
- Turn a decision into an automatic check where possible. A record informs, but only a check enforces.

## Start today

Create the folder `docs/adr/`, copy the template below and fill it for your last important decision. Use one number per record and never reuse it.

```markdown title="Template: docs/adr/0001-short-title.md"
# 0001: <what you decided>
Status: proposed | accepted | superseded by <number>, <date>
Context: <facts that force a decision>
Options: <at least two real options>
Decision: <the choice and its main reason>
Consequences: <advantages and disadvantages>
Review when: <the fact that would change the decision>
```

The MADR template is a more detailed alternative.

## Test yourself

??? question "A record says: 'Context: queues are modern.' What is wrong?"

    It names no fact that forces a decision. A good context describes the problem, for example a slow mail provider.

??? question "The warehouse system from the example is replaced. What do you do with the limit of 100 items?"

    The reason no longer exists. Check the rule again, and record the new decision. Mark the old record as superseded.

??? question "An agent finds records 0007 and 0015 about the same question. Which one applies?"

    Record 0015. The status of 0007 says that 0015 replaces it.

## Where this fits

Records explain **why**. [Specs](../spec-driven-development/index.md) say what the system must do. [Architecture documentation](../architecture-documentation/index.md) shows how it is built and links to the records in chapter 9.

## Sources

Checked 2026-12-27. The example records are fictional.

- [ADR organization: definitions](https://adr.github.io/)
- [Michael Nygard: Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- [MADR template 4.0.0](https://adr.github.io/madr/)
