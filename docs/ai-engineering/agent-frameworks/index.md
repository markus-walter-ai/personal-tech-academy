# AI Agent Frameworks

## What it is

An AI agent is a program in which a language model chooses the next step itself. The model can ask the program to run a tool, for example "look up order 42". An agent framework is a library that provides the repeated work around this: the loop, the tool calls, the saved state and the safety checks.

This topic compares five frameworks: **LangChain**, **LangGraph**, **Deep Agents**, the **Claude Agent SDK** and the **GitHub Copilot SDK**.

!!! tip "Key idea"

    All agent frameworks run the same loop. They differ in how much of it you control and how much comes ready-made.

## Overview

This is an **overview topic**. It explains the shared idea and helps you choose. The frameworks do not have their own topics yet.

```mermaid
flowchart TD
    M[Agent frameworks:<br/>idea and choice] --> G[You design the flow:<br/>LangGraph]
    M --> L[Ready loop, your tools:<br/>LangChain]
    M --> H[Ready harness with<br/>built-in tools]
    H --> D[Deep Agents]
    H --> C[Claude Agent SDK]
    H --> P[Copilot SDK]
    class M service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*How do the five frameworks relate?* They range from "you design every step" to "a complete agent comes ready-made".

| Framework | Basic idea | Models |
|---|---|---|
| LangGraph | you draw the flow as a graph of steps | any |
| LangChain | a ready agent loop for your own tools | many providers |
| Deep Agents | LangChain agent plus planning, files and subagents | many providers |
| Claude Agent SDK | the Claude Code agent as a library | Claude |
| GitHub Copilot SDK | the Copilot agent runtime as a library | Copilot models or your own key |

## Your learning path

| Step | Read | You can afterwards ... |
|---|---|---|
| 1 | [Level 1 Understand](levels/01-understand/index.md) (30 min) | explain agent, tool, agent loop and the two framework families |
| 2 | [Level 3 Decide](levels/03-decide/index.md) (45 min) | compare the five frameworks, list pros and cons, and write an ADR |

Framework deep dives with a tested lab: [LangGraph](langgraph/index.md) and the [Claude Agent SDK](claude-agent-sdk/index.md) (Levels 1, 2, 4 each). The framework choice is only one part of building agents. The [curriculum plan](../coverage-plan.md) lists the concept deep dives: agent loop, tools and MCP, context, patterns, security, evaluation and operations.

## Quick reference

Use this section to look things up after you have read the levels.

| Question | Short answer |
|---|---|
| Fixed steps with a few model decisions? | LangGraph, or no framework |
| Simple tool-calling agent, any model? | LangChain `create_agent` |
| Long tasks with planning and files, any model? | Deep Agents |
| Coding or file agent with Claude? | Claude Agent SDK |
| Agent for Copilot users, or many languages? | GitHub Copilot SDK |
