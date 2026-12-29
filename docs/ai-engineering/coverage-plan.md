# AI agents: curriculum plan

This page is the plan for the AI agents curriculum. It lists which topics and levels exist, which are planned and what each one will teach. It is a planning page, not a lesson. Start learning with [AI agent frameworks, Level 1](agent-frameworks/levels/01-understand/index.md).

Status: rows marked **available** have content; every other row is **planned**. The table is updated with each new topic.

## Why more than a framework comparison

The framework comparison answers *which library* to use. It does not teach how to build an agent that works well. That depends on concepts under every framework. You must know how the loop runs and how to design tools. You must control what the model sees in its context and choose a fitting pattern. Finally, the agent must be secured, tested and run. These concepts stay the same when you change the framework.

## Topic map

```mermaid
flowchart TD
    F[Agent frameworks<br/>overview] --> L[Agent loop]
    L --> T[Tools and MCP]
    L --> C[Context engineering]
    T --> P[Agent patterns]
    C --> P
    P --> S[Security]
    P --> E[Evaluation and operations]
    class F service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*How is the curriculum organized?* The overview gives the big picture. Seven concept topics go deeper, starting with the loop.

| Topic | Kind | Levels | Status |
|---|---|---|---|
| [AI agent frameworks](agent-frameworks/index.md) | overview | 1 Understand, 3 Decide | both available |
| [Agent loop](agent-loop/index.md) | concept | 1, 2 | available |
| [Tool design and MCP](tool-design-mcp/index.md) | concept and standard | 1, 2, 4 | available |
| [Context engineering](context-engineering/index.md) | concept | 1, 2, 4 | available |
| [Agent patterns](agent-patterns/index.md) | concept | 1, 2, 3 | available |
| [Agent security](agent-security/index.md) | concept | 1, 2, 4, 5 | available |
| [Agent evaluation](agent-evaluation/index.md) | practice | 1, 2, 4, 5 | available |
| [Agent operations](agent-operations/index.md) | practice | 1, 2, 4, 5 | available |
| [LangGraph](agent-frameworks/langgraph/index.md) | technology (under frameworks) | 1, 2, 4 | available |
| [Claude Agent SDK](agent-frameworks/claude-agent-sdk/index.md) | technology (under frameworks) | 1, 2, 4 | available |

## Learning order

1. Agent frameworks, Level 1 and Level 3 (available).
2. Agent loop, Level 1 and 2: trace one real conversation with tool calls.
3. Tool design and MCP, then context engineering, Level 1 and 2.
4. Agent patterns, Level 1 to 3: choose between workflow patterns and agents.
5. Agent security, then agent evaluation, then agent operations, Level 1 and 2.
6. Build labs: an MCP server for the Order Service, then LangGraph and Claude Agent SDK labs.
7. Operate levels: security, evaluation and operations in production.

The same example runs through all topics: the shop's **support agent** that reads orders from the Order Service. Each topic improves it: better tools, better context, a fitting pattern, then security, tests and operation.

## Scope per topic

Essential items are taught in a lesson step with key idea, visual, example and check. Recognition items are named once with a one-line meaning. Deferred items belong to a later level or another topic.

### Agent loop

| Item | Scope | Planned location |
|---|---|---|
| Messages, roles and the tool list sent to the model | Essential | Level 1, traced in Level 2 |
| Tool call and tool result as data; stop reasons | Essential | Level 1, traced in Level 2 |
| Parallel tool calls and tool errors returned to the model | Essential | Level 2 |
| Turn limit and when the loop ends | Essential | Level 2 |
| Reasoning effort and model choice | Recognition | Level 2, one paragraph |

### Tool design and MCP

| Item | Scope | Planned location |
|---|---|---|
| Good tools: few, consolidated, clear names and descriptions, typed inputs | Essential | Level 1 |
| Useful tool results and errors; token-efficient responses | Essential | Level 2 |
| Idempotent tools for safe retries | Essential | Level 2, links to architecture resilience |
| MCP roles: host, client, server; tools, resources and prompts | Essential | Level 1, traced in Level 2 |
| MCP transports (local process and HTTP) and authorization | Essential | Level 2 |
| Build an MCP server for the Order Service | Essential | Level 4 |
| MCP extensions and agent-to-agent protocols (A2A) | Recognition | Level 2 |

### Context engineering

| Item | Scope | Planned location |
|---|---|---|
| The context window as a limited budget | Essential | Level 1 |
| System prompt, examples and tool results: what the model reads | Essential | Level 1 |
| Compaction and clearing old tool results | Essential | Level 2 |
| Notes in files and to-do lists as memory | Essential | Level 2 |
| Retrieval just in time (RAG basics) | Essential | Level 2 |
| Prompt caching and cost | Essential | Level 4 |
| Embeddings and vector databases in depth | Deferred | later retrieval topic |

### Agent patterns

| Item | Scope | Planned location |
|---|---|---|
| Workflow or agent; start simple | Essential | Level 1 |
| Prompt chaining, routing, parallelization | Essential | Level 1, traced in Level 2 |
| Orchestrator–workers and evaluator–optimizer | Essential | Level 2 |
| Subagents and multi-agent systems: benefit and cost | Essential | Level 2 |
| Choose a pattern and write an ADR | Essential | Level 3 |

### Agent security

| Item | Scope | Planned location |
|---|---|---|
| Prompt injection, direct and through data | Essential | Level 1, traced in Level 2 |
| The lethal trifecta: private data, untrusted content, a way out | Essential | Level 1 |
| Excessive agency: too many tools, rights or autonomy | Essential | Level 2 |
| Least privilege, sandbox and human approval | Essential | Level 4 |
| Credentials for agents (workload identity, short-lived tokens) | Essential | Level 4, links to M2M Auth |
| Monitoring and incident handling for agents | Essential | Level 5 |
| Other OWASP LLM risks (supply chain, poisoning, misinformation) | Recognition | Level 2 |
| OWASP agentic risks ASI01 to ASI10, Rule of Two, memory poisoning | Recognition | [Attack vectors](agent-security/attack-vectors.md) |

### Agent evaluation

| Item | Scope | Planned location |
|---|---|---|
| Eval set from real tasks | Essential | Level 1 |
| Code checks and model-based grading (LLM as judge) | Essential | Level 2 |
| Outcome grading and trajectory grading | Essential | Level 2 |
| Regression runs in CI | Essential | Level 4 |
| Tracing: tokens, cost, latency, tool errors | Essential | Level 5 |

### Agent operations

| Item | Scope | Planned location |
|---|---|---|
| Budgets: turns, tokens and money | Essential | Level 1 |
| Timeouts, retries and rate limits | Essential | Level 2, links to architecture resilience |
| Durable execution and checkpoints | Essential | Level 2 |
| Validate model output before use | Essential | Level 2 |
| Build a runner with budget, retries, checkpoints and validation | Essential | Level 4 (added: Operate requires Build) |
| Hosting: self-hosted or managed agent service | Essential | Level 5 |
| Streaming progress to users | Recognition | Level 2 |

### Recognition only, no own topic

Computer use and browser agents, voice agents, structured outputs as an API feature.

### Deferred

Fine-tuning and reinforcement learning, training own models, comparison of vector databases.

## Links to existing topics

| Existing topic | Used in |
|---|---|
| [M2M Auth](../security/iam/m2m-auth/index.md) and workload identity | agent security: how an agent proves its identity to APIs |
| Architecture design principles (resilience, planned) | tool design and agent operations: retries, idempotency, timeouts |
| [Kubernetes](../cloud-infrastructure/container-orchestration/kubernetes/index.md) | agent operations: running agents and sandboxes as containers |

## Sources

Checked 2026-12-12. Primary sources for the scope; each lesson checks its own sources again.

- [Anthropic: Building effective agents (2024-12-19)](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: Effective context engineering for AI agents (2025-09-29)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Anthropic: Writing effective tools for agents (2025-09-11)](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [Model Context Protocol specification (version 2026-07-28)](https://modelcontextprotocol.io/specification/latest)
- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/). OWASP also lists an agentic top 10 for 2026; not yet checked.
- [Simon Willison: The lethal trifecta for AI agents (2025-06-16)](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) (moved from opentelemetry.io; status not yet checked)
