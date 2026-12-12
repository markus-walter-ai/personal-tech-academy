# The Agent Loop

## What it is

The agent loop is the repeated exchange between an agent program and a language model. The program sends the conversation and a list of tools. The model answers with text or with a request to run a tool. The program runs the tool, adds the result and asks again. Every agent framework runs this loop. This topic shows it without a framework, at the level of the actual messages.

!!! tip "Key idea"

    The model never runs anything. It returns data that asks for a tool, and the program decides, runs it and sends the result back.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What goes back and forth in one turn, and when does the loop stop? | 30 min |
| [2 Trace](levels/02-trace/index.md) | What do the real messages look like, how does the history grow, and how are parallel calls and errors handled? | 40 min |

*Which levels exist?* Understand and Trace. To choose a framework, use [AI agent frameworks, Decide](../agent-frameworks/levels/03-decide/index.md).

Before this topic, read [AI agent frameworks, Level 1](../agent-frameworks/levels/01-understand/index.md). It introduces agent, tool and the idea of the loop.

## Quick reference

| Stop reason | Meaning | Program action |
|---|---|---|
| `tool_use` | the model asks for one or more tools | run them, send all results, call again |
| `end_turn` | the model has finished | show the answer, stop |
| `max_tokens` | the answer was cut off | do not run a cut-off tool call; retry with a higher limit |
| `refusal` | the model declined | stop; do not run tools from this turn |

The names come from the Claude Messages API. Other providers use the same ideas with other field names.
