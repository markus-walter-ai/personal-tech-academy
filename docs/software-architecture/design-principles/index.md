# Architecture design principles

## What it is

A design principle is a rule of thumb for architecture decisions, such as "keep it simple" or "isolate failures". It names a goal, not a product. The same principles appear in almost every backend system, from a small web shop to a large platform. This topic teaches six of them with one growing example.

!!! tip "Key idea"

    Every principle solves a specific problem and adds a cost, so apply it only when the problem is real.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | Which six principles matter, what do they fix, what do they cost? | 40 min |
| [AWS mapping](levels/01-understand/aws-mapping.md) (optional) | How does the same design look with AWS services? | 30 min |

*Which levels exist?* Level 1 with an optional AWS mapping. Trace and Decide are planned: failure boundaries, delivery guarantees, consistency and trade-off decisions.

## Quick reference

| Principle | Fixes | Costs |
|---|---|---|
| keep it simple | needless parts and failures | must be revisited when needs grow |
| separate responsibilities | changes that break unrelated code | more interfaces |
| couple loosely | lock-in to one component's details | an interface to maintain |
| isolate failures | optional work breaking essential work | delay, backlog, recovery logic |
| make retries safe | duplicate effects after lost responses | key storage, concurrency control |
| stateless instances | capacity bound to one machine | load on shared storage |

Use the [Order Service reference system](../../reference-system/index.md) as optional context.

## Sources

Checked 2026-12-12. [Azure Architecture Center: design principles](https://learn.microsoft.com/azure/architecture/guide/design-principles/), [AWS Well-Architected reliability principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-design-principles.html).
