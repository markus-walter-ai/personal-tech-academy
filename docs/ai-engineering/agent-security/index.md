# Agent Security

## What it is

Agent security protects the people, data and systems that an AI agent can reach. An agent reads text from many sources and acts with tools. Any of that text can contain instructions that try to take control of the agent. Today no filter stops this reliably. Security therefore limits what a misled agent can do: few rights, checks in code, approval by a person, and monitoring.

!!! tip "Key idea"

    Assume that the model can be misled. Design the tools and rights so that a misled agent cannot cause serious harm.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What are prompt injection and the lethal trifecta, and which defenses exist? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How does an attack travel through the agent loop, and where does each defense act? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build a policy layer with least privilege, approval and an egress allowlist? | 45 min |
| [5 Operate](levels/05-operate/index.md) | How do you detect, handle and prevent incidents in production? | 40 min |

*Which levels exist?* Understand, Trace, Build and Operate. Level 4 contains a lab with tests that were run.

**Map of all risks:** [Attack vectors of a production agent](attack-vectors.md) lists the ten OWASP risks for agents and the Rule of Two. Use it to check a design (15 min).

**Practice:** [Lab concept: secure agent on local Kubernetes](lab-concept.md) is a build plan with login, MCP servers, token exchange and eleven security experiments. You build it yourself.

Before this topic, read [The Agent Loop, Level 1](../agent-loop/levels/01-understand/index.md).

## Quick reference

| Risk | First defense |
|---|---|
| prompt injection through data | mark external text as data; limit what follows from it |
| lethal trifecta | never combine private data, untrusted content and a way out in one session |
| excessive agency | few tools, few rights, approval for high-impact actions |
| leaked credentials | the agent never holds secrets; tools use short-lived tokens |
| unbounded consumption | turn, token and money limits per task |
