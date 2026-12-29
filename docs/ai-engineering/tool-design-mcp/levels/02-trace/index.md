# Tool Design and MCP: Trace

## What it is

Level 1 explained good tools and the roles in MCP. This level follows the real MCP messages between a host and the Order Service server. You see how the host discovers tools and how a call travels. You also learn the two kinds of errors and how to choose a transport. Finally, you make a changing tool safe to retry. The messages come from the Level 4 lab server.

!!! tip "Key idea"

    MCP uses JSON-RPC. The host lists the tools once, then sends one tools/call request per call. It gets a result or an error back.

## Overview

```mermaid
flowchart TD
    L[tools/list:<br/>discover tools] --> C[tools/call:<br/>run one tool]
    C --> R[Result with<br/>content]
    C -.->|tool failed| E[Result with<br/>isError: true]
    C -.->|bad request| P[JSON-RPC<br/>error]
    class R ok
    class E,P fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which outcomes can a call have?* A result, a result marked as a tool error, or a protocol error.

**Your path through this lesson** (40 minutes, no installation needed)

1. How does the host discover the tools? (8 min)
2. How does one call travel? (8 min)
3. Which two kinds of errors exist? (8 min)
4. Which transport fits? (8 min)
5. How do you make a changing tool safe to retry? (8 min)

You need [Level 1](../01-understand/index.md) and [The Agent Loop, Level 2](../../../agent-loop/levels/02-trace/index.md). **Example used in this lesson:** the lab server `order-service` with the tools `get_order_status` and `change_delivery_address`. The JSON is shortened from the output of the lab server.

## Step 1: How does the host discover the tools?

!!! tip "Key idea"

    The host asks the server for its tools. The server answers with names, descriptions, an input schema and an optional output schema.

!!! note "Definition: JSON-RPC"

    JSON-RPC is a simple protocol for remote calls. Each request has a method name and parameters. The answer contains a result or an error.

```json title="tools/list result from the lab server (shortened)"
{"tools": [{
  "name": "get_order_status",
  "description": "Return the shipping status of one order. Use it when a customer asks where an order is.",
  "inputSchema": {"type": "object", "required": ["order_id"],
                  "properties": {"order_id": {"type": "string"}}},
  "outputSchema": {"type": "object", "required": ["order_id", "status"],
                   "properties": {"order_id": {"type": "string"}, "status": {"type": "string"}}},
  "annotations": {"readOnlyHint": true}
}]}
```

| Field | Used by |
|---|---|
| `name`, `description`, `inputSchema` | the host passes them to the model as the tool definition |
| `outputSchema` | the host can validate structured results |
| `annotations` | hints such as read-only; the host treats them as untrusted |

*Who uses which field?* The model reads the first three. The host uses the rest for checks and display.

??? question "Quick check: Where did the description text in this answer come from?"

    From the docstring of the Python function in the lab server. The SDK builds the definition from the code.

## Step 2: How does one call travel?

!!! tip "Key idea"

    The model's tool call becomes a tools/call request. The server's result goes back to the model as the tool result.

```mermaid
sequenceDiagram
    participant M as Model
    participant H as Host (MCP client)
    participant S as MCP server
    participant O as Order Service
    M-->>H: tool_use get_order_status("42")
    H->>S: tools/call name, arguments
    S->>O: read order 42
    O-->>S: shipped
    S-->>H: result: content + structuredContent
    H->>M: tool_result
```

*Who translates what?* The host translates between the model's format and MCP. The server talks to the real system.

```json title="tools/call request and result (shortened)"
{"method": "tools/call", "params": {"name": "get_order_status", "arguments": {"order_id": "42"}}}

{"result": {"content": [{"type": "text", "text": "{\"order_id\": \"42\", \"status\": \"shipped\"}"}],
            "structuredContent": {"order_id": "42", "status": "shipped"},
            "isError": false}}
```

The text content is for the model. The structured content matches the output schema, so code can use it safely.

??? question "Quick check: Does the MCP server talk to the model?"

    No. Only the host talks to the model. The server only answers MCP requests from the host.

## Step 3: Which two kinds of errors exist?

!!! tip "Key idea"

    A failed tool returns a normal result with isError: true, so the model can react. A broken request returns a JSON-RPC error.

| Situation | How it is reported | Who sees it |
|---|---|---|
| order 999 does not exist | result, `isError: true`, text "Order 999 not found. Ask the customer to check the number." | the model, which can ask the customer |
| unknown tool name | JSON-RPC error, for example code `-32602` | the host; a bug to fix |
| unexpected crash in the tool code | result, `isError: true`, text "Error executing tool get_order_status" | the model, without a useful hint |

*Why are errors split?* Tool errors are part of the task. Protocol errors are faults in the integration.

The lab shows the last row. In the Python SDK, a planned error must be raised as `ToolError`. Any other exception produces only the generic text, so the model cannot correct itself.

??? question "Quick check: A tool raises ValueError('Invalid order_id'). What does the model see in the lab server?"

    Only "Error executing tool get_order_status". The SDK hides unexpected exceptions. Raise `ToolError` for errors the model should read.

## Step 4: Which transport fits?

!!! tip "Key idea"

    Use stdio when the host starts the server on the same machine. Use Streamable HTTP for a shared remote server, with authentication.

!!! note "Definition: Transport"

    The transport is how MCP messages travel between client and server. MCP defines two: stdio and Streamable HTTP.

| Transport | How it works | Typical use |
|---|---|---|
| stdio | the host starts the server as a subprocess; messages go through standard input and output | a local tool for one developer |
| Streamable HTTP | each message is an HTTP POST to one endpoint; replies come as JSON or a short event stream | a shared server for many hosts |

*Which transport for which case?* Local and personal: stdio. Shared and remote: Streamable HTTP.

!!! warning "Rules for HTTP servers"

    The specification requires validating the `Origin` header, to stop DNS rebinding attacks. A local server should bind to 127.0.0.1 only. Every connection should be authenticated. [Token exchange and downscoping](../../../../security/iam/authorization/oauth2/token-exchange.md) shows how a server then calls another API for the user.

??? question "Quick check: Ten agents in your company should use the same order tools. Which transport?"

    Streamable HTTP, behind authentication. One server is then deployed and secured once.

## Step 5: How do you make a changing tool safe to retry?

!!! tip "Key idea"

    A changing tool takes a request ID. A repeated call with the same ID returns the first result and changes nothing again.

A host may repeat a call after a timeout. It cannot know if the first call worked. So `change_delivery_address` takes a `request_id`.

!!! note "Definition: Idempotent tool"

    An idempotent tool has the same effect whether it runs once or several times with the same input.

| Call | Server action | Result |
|---|---|---|
| 1st: order 43, new address, `req-1` | changes the address, stores the result under `req-1` | `changed: true` |
| 2nd: same input, `req-1` (retry) | finds `req-1`, changes nothing | the same result as the 1st call |
| order 42 (shipped), `req-2` | refuses | `isError: true`, "already shipped" |

*What protects against a double change?* The stored result for the request ID.

The tool also declares `idempotentHint: true`. This is only a hint for the host. Safety comes from the code, not from the annotation.

??? question "Quick check: Who should create the request ID?"

    The host or the agent program, once per user request. Then every retry of that request uses the same ID.

## Putting it together

```mermaid
sequenceDiagram
    participant H as Host
    participant S as MCP server
    H->>S: tools/list
    S-->>H: tools with schemas and hints
    H->>S: tools/call get_order_status("999")
    S-->>H: isError: true, "not found, ask the customer"
    H->>S: tools/call change_delivery_address(43, ..., req-1)
    S-->>H: changed: true
    H->>S: same call again after a timeout
    S-->>H: same result, no second change
```

*What did the trace show?* Discovery once, then calls whose results, errors and retries all stay safe for the model.

**You can now:**

- read a tools/list answer and name the fields the model sees
- trace a tools/call through host, server and backend
- tell tool errors from protocol errors
- choose between stdio and Streamable HTTP
- design a changing tool with a request ID

## Check your understanding

??? question "1. What does the host do with the inputSchema it gets from tools/list?"

    It passes it to the model as part of the tool definition, so that the model fills valid inputs.

??? question "2. Why should 'order not found' be a result with isError and not a JSON-RPC error?"

    It is a normal outcome of the task. The model must see it to ask the customer. JSON-RPC errors are for broken requests.

??? question "3. Spot the mistake: 'Our tool is marked readOnlyHint, so the host can skip all approval checks.'"

    Annotations are hints and are untrusted unless the server is trusted. The code must enforce what the tool may do.

??? question "4. A local MCP server listens on 0.0.0.0 without authentication. What is the risk?"

    Other machines in the network can call its tools. Bind it to 127.0.0.1 and add authentication for remote use.

??? question "5. Why does a retry of change_delivery_address not change the address twice?"

    The server stores the result under the request ID. A second call with the same ID returns that result.

??? question "6. In the lab, why do the tests raise ToolError and not ValueError?"

    The SDK only passes the message of a `ToolError` to the client. Other exceptions become a generic error text.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Build the server yourself in [Level 4](../04-build/index.md).
- Next in the [curriculum plan](../../../coverage-plan.md): context engineering.

## Sources

Checked 2026-12-12. JSON shortened from the lab server output (mcp Python SDK 2.3.0).

- [MCP specification 2026-07-28: Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [MCP specification 2026-07-28: Transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)
- [MCP specification 2026-07-28: Architecture](https://modelcontextprotocol.io/specification/2026-07-28/architecture)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
