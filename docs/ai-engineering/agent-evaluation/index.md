# Agent Evaluation

## What it is

Agent evaluation measures how well an AI agent does its job. An agent gives different answers to the same request and takes many steps. A quick manual test therefore says little. An evaluation, or eval, runs a fixed set of real tasks several times. Graders score the results, so you can compare versions and catch a change that makes the agent worse.

!!! tip "Key idea"

    You cannot improve what you do not measure. Build a small eval set from real tasks early, and run it on every change.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What is an eval, and how do you build a first eval set? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How are trials graded by code and by models, and what do pass@k and pass^k say? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build an eval harness and run it as a regression gate in CI? | 45 min |
| [5 Operate](levels/05-operate/index.md) | How do you trace an agent in production and feed real cases back into the evals? | 40 min |

*Which levels exist?* Understand, Trace, Build and Operate. Level 4 contains a lab with tests that were run.

Before this topic, read [The Agent Loop, Level 1](../agent-loop/levels/01-understand/index.md).

## Quick reference

| Term | Meaning |
|---|---|
| task | one test case with inputs and success criteria |
| trial | one attempt at a task; run several per task |
| grader | logic that scores a trial: code, a model, or a person |
| outcome | the final state, for example whether the address really changed |
| pass^k | the share of tasks that pass in all k trials: reliability |
