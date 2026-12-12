# Claude Agent SDK

## What it is

The Claude Agent SDK is Anthropic's library for Python and TypeScript that gives your program the agent loop, tools and context management of Claude Code. You give it a prompt and options. It runs the loop: Claude reads files, runs commands or calls your own tools until the task is done. You control which tools exist, what needs permission, and what your code checks before each tool call.

!!! tip "Key idea"

    The SDK gives you a ready agent harness. Your main work is to choose its tools and to limit what it may do.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What does the SDK provide, and which controls does it offer? | 30 min |
| [2 Trace](levels/02-trace/index.md) | How is a tool call decided: hooks, rules, modes and your permission callback? | 40 min |
| [4 Build](levels/04-build/index.md) | How do you build a support agent with custom tools, a hook and approval? | 45 min |

*Which levels exist?* Understand, Trace and Build. Level 4 contains a lab whose offline tests were run with SDK version 0.2.193.

Before this topic, read [AI Agent Frameworks, Level 1](../levels/01-understand/index.md) for the comparison with other frameworks.

## Quick reference

| Need | SDK feature |
|---|---|
| run the agent | `query(prompt=..., options=ClaudeAgentOptions(...))` |
| own tools | `@tool` and `create_sdk_mcp_server`; Claude sees `mcp__<server>__<tool>` |
| limit tools | `tools`, `allowed_tools`, `disallowed_tools` |
| check calls in code | hooks such as `PreToolUse`; the `can_use_tool` callback |
| limit cost | `max_turns`, `max_budget_usd` |
