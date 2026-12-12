# Exercise solution

**Code-review agent.** The path is open: the agent must read code, run tests and react to results, so it is an agent. It needs files and a shell, so a ready harness fits. The team uses Claude, so the Claude Agent SDK is a natural choice; the Copilot SDK is an alternative because developers have Copilot. It runs in a container with no production credentials, and network access is limited. Only the tools it needs are allowed.

**Order agent.** Customer questions are open, so it is an agent, but it needs only two tools. LangChain `create_agent` with `HumanInTheLoopMiddleware` for address changes is enough. The provider can change by model string. If a fixed refund flow arrives, that flow moves to LangGraph.

**ADR.** Context: two agents, two allowed providers, Copilot available. Options: the five frameworks. Decision: Claude Agent SDK in a container for code review; LangChain for the order agent; order tools as an MCP server. Consequences: the code-review agent is tied to Claude; the container and its permissions need maintenance; tools stay reusable through MCP.
