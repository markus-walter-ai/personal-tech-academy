# LangGraph

## What it is

LangGraph is an open-source Python and JavaScript library for building agents and workflows as graphs. A graph has nodes, which are normal functions, and edges, which decide the next node. All nodes read and update one shared state. LangGraph saves this state after each step. A run can therefore pause for a person, survive a crash and continue later. It works with any model provider.

!!! tip "Key idea"

    LangGraph gives you control of the flow and durable state. You write the steps; it runs them, saves them and resumes them.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What are state, nodes, edges and checkpoints in LangGraph? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How does a run move through the graph, pause for approval and resume? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build and test an address-change graph with approval and retries? | 45 min |

*Which levels exist?* Understand, Trace and Build. Level 4 contains a lab with tests that were run with LangGraph 1.3.3.

Before this topic, read [AI Agent Frameworks, Level 1](../levels/01-understand/index.md) for the comparison with other frameworks.

## Quick reference

| Concept | LangGraph API |
|---|---|
| shared state | a `TypedDict`, optionally with reducers such as `operator.add` |
| step | a node: `graph.add_node("name", function)` |
| fixed and conditional transitions | `add_edge`, `add_conditional_edges` |
| saved progress | a checkpointer, such as `InMemorySaver`, and a `thread_id` |
| human approval | `interrupt(...)` in a node; resume with `Command(resume=...)` |
