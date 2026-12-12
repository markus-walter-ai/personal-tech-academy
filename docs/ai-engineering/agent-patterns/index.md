# Agent Patterns

## What it is

Agent patterns are proven ways to combine language model calls, tools and normal code. Some are workflows: code fixes the steps and the model does single tasks. Others are agents: the model decides the next step itself. Several agents can also work together. Choosing the simplest pattern that solves the task is the main design decision of an AI system.

!!! tip "Key idea"

    Start with the simplest pattern that works. Add model autonomy and more agents only when the task needs it and the value pays for it.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | Which workflow patterns, agent forms and multi-agent forms exist? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How does each pattern run step by step in the online shop, and what does it cost? | 40 min |
| [3 Decide](levels/03-decide/index.md) | Which pattern fits a task, and how do you record the choice? | 40 min |

*Which levels exist?* Understand, Trace and Decide.

Before this topic, read [The Agent Loop, Level 1](../agent-loop/levels/01-understand/index.md).

## Quick reference

| Pattern | Use when | Example in the shop |
|---|---|---|
| prompt chaining | the task splits into fixed steps | draft a reply, check it, send it |
| routing | inputs fall into distinct categories | sort emails into returns, delivery, billing |
| parallelization | subtasks are independent, or several opinions help | check tone and policy at the same time |
| orchestrator–workers | subtasks are not known in advance | investigate a delayed delivery across systems |
| evaluator–optimizer | clear criteria for a good result exist | improve a reply until it passes a checklist |
| agent | open path, many steps, tools | support agent with order tools |
| multi-agent | broad, parallel research worth the cost | compare 30 carriers for a new contract |
