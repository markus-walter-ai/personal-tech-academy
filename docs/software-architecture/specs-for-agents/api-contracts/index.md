# API Contracts

## What it is

An API contract is a file that describes how two software parts talk to each other. It lists the possible requests or messages, their fields and the possible answers. Both teams agree on it. Because a program can read the file, tools can check messages, create documentation and offer a test server.

!!! tip "Key idea"

    A contract turns an agreement between teams into a file that a machine can check.

## Overview

```mermaid
flowchart TD
    Q[How do the parts talk?] --> R[Request and answer]
    Q --> E[Messages and events]
    R --> O[OpenAPI]
    E --> A[AsyncAPI]
    class O,A authority
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
```

*Which format fits which style?* OpenAPI describes HTTP requests. AsyncAPI describes messages.

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What is in a contract, and what does it protect you from? | 20 min |

To choose between requests and events, read [Event-driven architecture](../../event-driven-architecture/index.md). The [overview topic](../index.md) shows where contracts belong.

## Quick reference

| Question | OpenAPI | AsyncAPI |
|---|---|---|
| Describes | HTTP operations | messages on channels |
| Main parts | `paths`, `components` | `channels`, `operations` |
| Typical transport | HTTP | Kafka, MQTT, queues |
| Sender waits for an answer | yes | usually not |
