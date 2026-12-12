# Tool Design and MCP

## What it is

Tools are the functions an agent may ask its program to run. How you name, describe and shape them decides how well the model uses them. The Model Context Protocol (MCP) is an open standard for offering tools and data to any agent host. A tool written once as an MCP server works in every host that supports MCP.

!!! tip "Key idea"

    The model only sees a tool's name, description and schema. Design these like an interface for a new colleague who cannot ask questions.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What makes a good tool, and what is MCP? | 30 min |
| [2 Trace](levels/02-trace/index.md) | What do MCP messages look like, how are errors reported, and which transport fits? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build and test an MCP server for the Order Service? | 50 min |

*Which levels exist?* Understand, Trace and Build. Level 4 contains a lab with tests that were run.

Before this topic, read [The Agent Loop, Level 1](../agent-loop/levels/01-understand/index.md).

## Quick reference

| Tool design rule | Why |
|---|---|
| few, task-shaped tools | fewer wrong choices, less context |
| clear name and description, when to use it | the model chooses from this text |
| validated, typed inputs | model output is untrusted input |
| short, meaningful results | results stay in the context and cost tokens |
| errors that say what to do next | the model can correct itself |
| request IDs for changing tools | safe retries |

| MCP feature | Controlled by | Example |
|---|---|---|
| tool | the model | `get_order_status` |
| resource | the host application | `order://42` |
| prompt | the user | a template "summarize an order" |
