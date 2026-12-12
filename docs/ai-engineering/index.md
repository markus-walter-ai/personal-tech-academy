# AI Engineering

## What it is

AI engineering builds software that uses large language models as one part of a larger program. The model writes text or decides on a next step. Normal code checks the result, calls other systems and keeps the data.

## Overview

| Topic | What you learn | Levels |
|---|---|---|
| [AI agent frameworks](agent-frameworks/index.md) | what an agent is, and how LangChain, LangGraph, Deep Agents, the Claude Agent SDK and the GitHub Copilot SDK compare | 1, 3 |

*What is available?* One overview topic about the frameworks.

**Planned deep dives** (see the [curriculum plan](coverage-plan.md)):

| Topic | What you will understand | Levels |
|---|---|---|
| [Agent loop](agent-loop/index.md) | what the model and the program exchange in each turn | 1, 2 |
| [Tool design and MCP](tool-design-mcp/index.md) | how to design tools and share them through the Model Context Protocol | 1, 2, 4 |
| [Context engineering](context-engineering/index.md) | what the model sees, and how to keep long runs within the context window | 1, 2, 4 |
| [Agent patterns](agent-patterns/index.md) | when to use a workflow pattern, an agent or several agents | 1, 2, 3 |
| [Agent security](agent-security/index.md) | prompt injection, excessive agency and how to limit damage | 1, 2, 4, 5 |
| [Agent evaluation](agent-evaluation/index.md) | how to test agents with eval sets and traces | 1, 2, 4, 5 |
| [Agent operations](agent-operations/index.md) | budgets, retries, durable runs and hosting | 1, 2, 4, 5 |

*Why these topics?* They stay the same when you change the framework. The framework comparison alone does not teach them.
