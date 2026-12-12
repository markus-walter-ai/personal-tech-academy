# Agent Operations

## What it is

Agent operations is the work of running an AI agent reliably in production. An agent depends on a model API that can be slow, busy or briefly unavailable. Its loop can run longer than planned, and its process can crash in the middle of a task. Operations adds budgets, timeouts, retries, checkpoints and output validation. It also covers where the agent runs: on your own servers or on a managed service.

!!! tip "Key idea"

    Treat every model call and tool call as an unreliable network call, and every model output as unchecked input.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What can go wrong when an agent runs, and which controls exist? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How do retries, rate limits, checkpoints and output validation behave step by step? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build a runner with a budget, retries, checkpoints and validation? | 45 min |
| [5 Operate](levels/05-operate/index.md) | Where do you host the agent, and how do you keep it reliable and affordable? | 40 min |

*Which levels exist?* Understand, Trace, Build and Operate. Level 4 contains a lab with tests that were run.

Before this topic, read [The Agent Loop, Level 1](../agent-loop/levels/01-understand/index.md).

## Quick reference

| Problem | Control |
|---|---|
| endless loop or high cost | budget: turns, tokens and money per task |
| slow or busy API (429, 529, timeouts) | timeouts and retries with backoff and jitter |
| process crash in the middle of a task | checkpoints and idempotent tools |
| invalid model output | structured outputs and validation in code |
| who runs the loop | self-hosted or a managed agent service |
