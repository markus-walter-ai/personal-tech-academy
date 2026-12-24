# Event-Driven Architecture

## What it is

In an event-driven architecture, a service announces that something happened. Other services react if they are interested. The announcing service does not know who reacts. This makes it easy to add new reactions later. The price is a system that is harder to follow and not up to date everywhere at once.

!!! tip "Key idea"

    You can build the same function with direct calls. Events change who must know whom, and what happens when one part fails.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do direct calls, queues and events differ? | 25 min |
| [2 Trace](levels/02-trace/index.md) | What happens to one event, also when something fails? | 35 min |
| [3 Decide](levels/03-decide/index.md) | Which solution fits which scenario, and why? | 45 min |

*Which levels exist?* Understand, Trace and Decide. Level 3 compares six scenarios with their architecture and the reasons.

Before this topic, read [Design Principles, Level 1](../design-principles/levels/01-understand/index.md).

## Quick reference

| Need | Solution | AWS example |
|---|---|---|
| the caller needs the answer now | direct call | HTTP behind a load balancer |
| one receiver, work can wait | queue | Amazon SQS |
| several receivers react to one fact | event bus, with a queue per receiver | Amazon EventBridge and SQS |
| simple broadcast to many subscribers | publish/subscribe topic | Amazon SNS |
| continuous data, read again later | stream | Amazon Kinesis Data Streams or Kafka (Amazon MSK) |
| fixed steps that may need an undo | workflow | AWS Step Functions |
