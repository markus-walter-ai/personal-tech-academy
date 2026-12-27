# Architecture Decision Records

## What it is

An architecture decision record (ADR) is a short text about one important technical decision. It keeps the situation, the choice and the consequences. Teams collect these records in a numbered list. Later, a new colleague or an AI agent can see why the system looks the way it does.

!!! tip "Key idea"

    Record the reason while you still know it. The code will show only the result.

## Overview

```mermaid
flowchart TD
    C[Context] --> O[Options]
    O --> D[Decision]
    D --> K[Consequences]
```

*What does a record contain?* The path from the situation to the result, including the price.

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do you write a record, and what happens when it changes? | 15 min |

The [overview topic](../index.md) shows how records connect to specs and architecture documents.

## Quick reference

| Status | Meaning |
|---|---|
| proposed | the team still discusses it |
| accepted | it applies |
| deprecated | it no longer applies |
| superseded | another record replaces it |
