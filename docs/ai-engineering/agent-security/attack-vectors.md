# Attack Vectors of a Production Agent

## What it is

This page is a map. It answers one question: **through which ways can someone attack an agent in production, and which control limits each way?** The levels of this topic explain prompt injection in depth. This page adds the other ways in, and a rule to check a design quickly.

!!! tip "Key idea"

    You cannot prevent prompt injection reliably. Assume that the model will be misled, and make sure that code, rights and closed exits limit the harm.

!!! note "Definition: Attack vector"

    An attack vector is a way through which an attacker gets into a system.

## Overview

```mermaid
flowchart TD
    I[Inputs: user, web pages,<br/>emails, tool results] --> A[Agent]
    S[Stored text: memory,<br/>search index] --> A
    P[Parts: tools, MCP servers,<br/>other agents] --> A
    A --> G{Check in code}
    G -->|allowed| X[Action]
    G -->|denied| L[Blocked and logged]
    class L ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Where can an attacker enter?* Through inputs, stored text and the parts that the agent is built from. All ways lead to the same last check before an action.

**Example used on this page:** the shop's support agent. It reads orders and product reviews, and it can send emails.

## The ten risks

OWASP published the Top 10 for Agentic Applications 2026 in December 2025. It covers agents that plan, remember and act. The Top 10 for LLM Applications, used in [Level 2](levels/02-trace/index.md), covers the model inside an application.

| Risk | Example in the shop | First control |
|---|---|---|
| ASI01 Agent Goal Hijack | a review tells the agent to email addresses | separate untrusted text from powerful tools |
| ASI02 Tool Misuse and Exploitation | an allowed email tool sends customer data | check arguments in code |
| ASI03 Identity and Privilege Abuse | one technical account can read every order | act with the user's rights; short-lived tokens |
| ASI04 Agentic Supply Chain Vulnerabilities | an MCP server hides instructions in a tool description | approved servers only; pinned versions |
| ASI05 Unexpected Code Execution | the agent runs a command from a web page | sandbox without network and secrets |
| ASI06 Memory and Context Poisoning | a false refund rule is stored in memory | store the origin; check every write |
| ASI07 Insecure Inter-Agent Communication | a fake agent orders a refund | authenticate agents; sign messages |
| ASI08 Cascading Failures | one wrong plan starts 500 emails | rate limits and stop rules |
| ASI09 Human-Agent Trust Exploitation | a person approves a convincing but false summary | show the real arguments |
| ASI10 Rogue Agents | a compromised agent keeps leaking data | monitoring and a kill switch |

For ASI03, [Token exchange and downscoping](../../security/iam/authorization/oauth2/token-exchange.md) shows how the user's rights travel from the agent through an MCP server to an API.

*How do you use the table?* Go through it once per agent. Write down which control you have for each row, and which rows do not apply.

The examples and the choice of first control are ours. OWASP lists more controls for each risk.

## Is the design safe enough? The Rule of Two

!!! note "Definition: Agents Rule of Two"

    Until prompt injection can be detected reliably, an agent should have at most two of three properties in one session. **A:** it processes untrusted input. **B:** it can access private data or sensitive systems. **C:** it can change state or communicate externally.

The rule comes from Meta (2025). It extends the [lethal trifecta](levels/01-understand/index.md): property C also includes changes, not only ways to send data out.

| Session of the support agent | Properties | Result |
|---|---|---|
| summarize reviews | A | can run alone |
| change the address of the signed-in customer's order | B, C | can run alone, with the customer's rights |
| read a stranger's email, look up the order, reply | A, B, C | needs a person or a split |

*What can you do in the third case?* Two options are common:

- **Split the work.** A model without tools reads the email and returns only fixed fields, such as an order number. Code validates the fields. This is the dual LLM pattern from [Level 2](levels/02-trace/index.md).
- **Ask a person.** The agent writes a draft. A person sees the real recipient and text, and then sends it.

!!! warning "The rule is a minimum"

    Meta calls it a supplement to principles such as least privilege, not a replacement. It does not cover mistakes of the model or excessive rights.

## Why is a filter not enough?

Researchers tested 12 published defenses against jailbreaks and prompt injection. They adapted each attack to the defense. Most defenses failed in more than 90% of the attacks, although many had first reported rates near zero.

*What follows from this?* Test your agent with attacks that know your defense. A fixed list of old attack phrases says little. Use a filter as an additional layer and as a signal for monitoring.

## Memory: a way in that is easy to miss

An injection normally ends with its session. Text in memory comes back in a later session, when nobody thinks about its origin.

The guard from the [Level 4 lab](levels/04-build/index.md) shows the problem. We ran it with a memory tool that returns a text copied from a review. Before the email, the agent also read an order.

| Metadata of `read_memory` | Decision for `send_email` |
|---|---|
| no flag | ask: needs human approval |
| `untrusted=True` | deny: lethal trifecta |

*What went wrong in the first row?* The guard no longer knew that the text came from outside. Keep the origin with each memory entry. If you cannot, treat all memory as untrusted.

## In which order do you build the controls?

1. **Reduce.** Remove tools and rights that the task does not need.
2. **Separate.** Apply the Rule of Two to each session.
3. **Check in code.** Decide on every tool call outside the model ([Level 4](levels/04-build/index.md)).
4. **Close the exits.** Allow only known hosts and recipients. Do not load images or links from unknown addresses.
5. **Observe and test.** Log every decision and repeat attacks after each change ([Level 5](levels/05-operate/index.md)).

*Why this order?* Steps 1 to 4 still work when the model is misled. Prompt wording and filters come on top.

**Trade-off:** each step takes some freedom from the agent. For an internal agent that reads only trusted data, steps 1 and 3 can be enough. An agent that reads emails from strangers needs all five.

CaMeL, a research design with authors from Google DeepMind, goes further. It separates control flow from data flow and checks the origin of values before each action. We did not test it.

## Check your understanding

??? question "1. A team says: 'Our agent reads only internal documents, so property A does not apply.' What do you ask?"

    Who can write into these documents? Tickets, uploaded files and copied emails often contain text from outside.

??? question "2. An agent reads customer emails, looks up orders and replies by itself. Which change do you propose first?"

    It has all three properties. Split off a reader without tools, or let a person send the reply.

??? question "3. Why does a poisoned memory entry matter more than one poisoned web page?"

    It returns in later sessions, and its origin is often lost. The page affects only sessions that read it.

??? question "4. A vendor shows a filter with a 1% attack success rate. What do you want to know?"

    Whether the attackers knew the filter and could adapt. Results against a fixed attack list do not show that.

## Sources

Checked 2026-12-29. The OWASP page could not be opened during this check. The ten titles were compared with the Aikido summary.

- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/ai-security-initiative/top-10-for-agentic-applications/)
- [Aikido: OWASP Top 10 for Agentic Applications, summary](https://aikido.dev/blog/owasp-top-10-agentic-applications)
- [Meta: Agents Rule of Two (2025-10-31)](https://ai.meta.com/blog/practical-ai-agent-security/)
- [Nasr et al.: The Attacker Moves Second (arXiv 2510.09023, 2025)](https://arxiv.org/abs/2510.09023)
- [Beurer-Kellner et al.: Design Patterns for Securing LLM Agents against Prompt Injections (arXiv 2506.08837, 2025)](https://arxiv.org/abs/2506.08837)
- [Debenedetti et al.: Defeating Prompt Injections by Design, CaMeL (arXiv 2503.18813, 2025)](https://arxiv.org/abs/2503.18813)
