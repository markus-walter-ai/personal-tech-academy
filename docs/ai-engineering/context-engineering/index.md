# Context Engineering

## What it is

Context engineering is the work of choosing what a language model sees in each request: instructions, tool definitions, examples, history, tool results and retrieved data. The model knows only this text, and the space for it is limited. Long agent runs fill it quickly. Context engineering keeps the most useful information in view and moves the rest out, into summaries, files or later lookups.

!!! tip "Key idea"

    Treat the context as a small, expensive budget. Keep the smallest set of tokens that lets the model take the next step well.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What is in the context, and how do long runs stay within it? | 30 min |
| [2 Trace](levels/02-trace/index.md) | Where do the tokens go in a long run, and what do clearing, compaction, notes and caching change? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you implement clearing, safe compaction, notes and a caching cost check? | 45 min |

*Which levels exist?* Understand, Trace and Build. Level 4 contains a lab with tests that were run.

Before this topic, read [The Agent Loop, Level 2](../agent-loop/levels/02-trace/index.md).

## Quick reference

| Technique | Use when | Cost |
|---|---|---|
| clear old tool results | old results are no longer needed | the model cannot reread them |
| compaction (summary) | the history nears the limit | details not in the summary are lost |
| notes in a file | facts must survive compaction or a new session | the agent must write and read them |
| just-in-time retrieval | data is large or changes | an extra tool call when needed |
| prompt caching | a long, stable prefix repeats | a small write premium on the first request |
