# Specs and Knowledge for AI Agents

## What it is

A coding agent is an AI program that changes code for you. It knows only what it can read. The code shows how a system works today. It does not show what the product needs, which limits apply, or why the team chose this design. This topic explains how to write that knowledge down so that people and agents can both use it.

!!! tip "Key idea"

    Keep product knowledge as short, linked text files next to the code. Then every person and every agent works from the same facts.

## Overview

This is an **overview topic**. It explains the shared idea and helps you choose a structure. Four subtopics explain the formats.

```mermaid
flowchart TD
    M[Knowledge for agents] --> S[Specs:<br/>what to build]
    M --> C[Contracts:<br/>how parts talk]
    M --> A[Architecture docs:<br/>how it is built]
    M --> D[Decision records:<br/>why it is so]
    class M service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Which kinds of knowledge exist?* Each kind answers one question, and each has its own common format.

| Topic | Question it answers | Common formats |
|---|---|---|
| [Spec-driven development](spec-driven-development/index.md) | What must the system do? | Markdown specs, EARS sentences |
| [API contracts](api-contracts/index.md) | How do two parts talk? | OpenAPI, AsyncAPI |
| [Architecture documentation](architecture-documentation/index.md) | How is the system built? | arc42, C4 diagrams |
| [Decision records](decision-records/index.md) | Why is it built this way? | Architecture decision records |

## Your learning path

| Step | Read | You can afterwards ... |
|---|---|---|
| 1 | [Level 1 Understand](levels/01-understand/index.md) (20 min) | explain which knowledge an agent needs and how it finds it |
| 2 | The four subtopics above (10 to 20 min each) | read and write a small example of each format |
| 3 | [Level 3 Decide](levels/03-decide/index.md) (35 min) | choose a repository structure and tools for your team |

What the model sees in one request is a different question. [Context engineering](../../ai-engineering/context-engineering/index.md) explains it.

## Quick reference

| I want to write down ... | Put it in ... |
|---|---|
| a rule for the whole product | a product requirement with an ID |
| the part one service adds | a component requirement that names the product ID |
| a request or an event | a contract file |
| a limit, for example a maximum size | the spec of the component that enforces it |
| the reason for a choice | a decision record |
| commands and pointers for agents | `AGENTS.md` |
