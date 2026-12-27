# Spec-Driven Development

## What it is

Spec-driven development means that you agree on a written specification before anyone writes code. The specification says what the system must do. A person reviews it. Then an AI coding agent or a developer builds against it. The aim is to find a misunderstanding in a short text and not in a large code change.

!!! tip "Key idea"

    Review the intention first, while a change still costs one sentence.

## Overview

```mermaid
flowchart TD
    S[Specify:<br/>what] --> P[Plan:<br/>how]
    P --> T[Tasks:<br/>small steps]
    T --> I[Implement<br/>and check]
```

*Which stages exist?* You decide what, then how, then in which steps. Only then does code appear.

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do you get from an idea to checked code? | 20 min |

Higher levels are planned only if they are needed. The [overview topic](../index.md) helps you choose a tool.

## Quick reference

| Sentence pattern (EARS) | Use it for |
|---|---|
| The *system* shall ... | a rule that always applies |
| When *trigger*, the *system* shall ... | a reaction to an event |
| While *state*, the *system* shall ... | behavior during a state |
| Where *feature*, the *system* shall ... | an optional feature |
| If *trigger*, then the *system* shall ... | an error or unwanted case |
