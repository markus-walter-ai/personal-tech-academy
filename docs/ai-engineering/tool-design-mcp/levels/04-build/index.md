# Tool Design and MCP: Build

## What you will build

You build an MCP server that gives agents safe access to the Order Service. It offers a read-only status tool, a changing tool that is safe to retry, and a resource. Tests check each rule from Level 1 and Level 2. A last test starts the server like a real host does, over stdio. You need no API key and no cloud account.

!!! tip "Key idea"

    A good MCP server validates every input and returns errors the model can act on. Its changing tools are safe to repeat.

## Overview

```mermaid
flowchart LR
    S1[1. Read-only<br/>tool] --> S2[2. Helpful<br/>errors]
    S2 --> S3[3. Safe<br/>changing tool]
    S3 --> S4[4. Connect<br/>a host]
```

*How do the stages build on each other?* Each stage adds to the same file, `server.py`, and has its own tests.

**Your path through this lesson** (50 minutes)

1. How do I offer a read-only tool? (12 min)
2. How do I return errors the model can use? (12 min)
3. How do I make a changing tool safe to retry? (14 min)
4. How does a host connect to the server? (12 min)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder. `orders.py` is a small in-memory stand-in for the Order Service with orders 42 (shipped) and 43 (in packing).

Set up once, from a local copy of this repository:

```sh title="Terminal: set up the lab"
cd docs/ai-engineering/tool-design-mcp/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

The last command runs all tests of the finished lab. On 2026-12-12 with `mcp` 2.3.0 and Python 3.12 the result was `7 passed`.

## Step 1: How do I offer a read-only tool?

!!! tip "Key idea"

    A decorated Python function becomes an MCP tool. Its name, docstring and type hints become the tool definition.

!!! note "Definition: MCPServer"

    `MCPServer` is the high-level server class of the MCP Python SDK. Its `@mcp.tool()` decorator turns a function into a tool.

```python title="server.py (excerpt): a read-only tool with typed output"
class OrderStatus(TypedDict):
    order_id: str
    status: str


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_order_status(order_id: str) -> OrderStatus:
    """Return the shipping status of one order. Use it when a customer asks where an order is."""
    order = check_order_id(order_id)
    return {"order_id": order_id, "status": order["status"]}
```

| Code element | Becomes in the tool definition |
|---|---|
| function name | `name` |
| docstring | `description` |
| `order_id: str` | `inputSchema` with a required string |
| return type `OrderStatus` | `outputSchema`; results come as `structuredContent` |

*Where does each part of the definition come from?* From the code. Keep the docstring as clear as an API document.

The test `test_status_of_known_order` checks that order 42 returns `{"order_id": "42", "status": "shipped"}`.

??? question "Quick check: What happens if the function returns a plain dict instead of OrderStatus?"

    The SDK cannot build an output schema, so the result has text content only. With `structured_output=True` the SDK refuses a plain `dict` at start-up.

## Step 2: How do I return errors the model can use?

!!! tip "Key idea"

    Validate the input first, and raise ToolError with a message that names the problem and the next step.

```python title="server.py (excerpt): one validation for all tools"
ORDER_ID = re.compile(r"^\d{1,3}$")


def check_order_id(order_id: str) -> dict:
    """Validate the input and return the order, or raise an error text the model can act on."""
    if not ORDER_ID.match(order_id):
        raise ToolError(f"Invalid order_id '{order_id}'. Use 1 to 3 digits, for example '42'.")
    order = orders.get(order_id)
    if order is None:
        raise ToolError(f"Order {order_id} not found. Ask the customer to check the number.")
    return order
```

| Input | Result the model sees |
|---|---|
| `"42"` | status of order 42 |
| `"999"` | `isError`, "Order 999 not found. Ask the customer to check the number." |
| `"42; DROP TABLE"` | `isError`, "Invalid order_id … Use 1 to 3 digits" |

*What does each input produce?* A result, or an error that tells the model what to do.

!!! warning "Use ToolError, not ValueError"

    In the lab's first version, `ValueError` was used. The model then saw only "Error executing tool get_order_status". The SDK hides unexpected exceptions on purpose.

??? question "Quick check: Why validate order_id with a strict pattern, even if the backend would reject bad values?"

    Model output is untrusted. A strict check stops injection and odd values early and gives a clear error.

## Step 3: How do I make a changing tool safe to retry?

!!! tip "Key idea"

    Store each result under its request ID. A repeated request returns the stored result and changes nothing.

```python title="server.py (excerpt): idempotent address change"
@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True))
def change_delivery_address(order_id: str, new_address: str, request_id: str) -> AddressChange:
    """Change the delivery address of an order that is not shipped yet. ..."""
    if request_id in orders.CHANGES:
        return orders.CHANGES[request_id]
    order = check_order_id(order_id)
    if order["status"] == "shipped":
        raise ToolError(f"Order {order_id} is already shipped. The address can no longer change.")
    order["address"] = new_address
    result = {"order_id": order_id, "address": new_address, "changed": True}
    orders.CHANGES[request_id] = result
    return result
```

| Test | Checks |
|---|---|
| `test_address_change_is_idempotent` | a second call with `req-1` returns the first result and does not change the address again |
| `test_shipped_order_cannot_change` | order 42 returns `isError` with "already shipped" |

*Which rules do the tests protect?* Safe retries and the business rule for shipped orders.

The lab stores results in memory. A real server stores them in a database with the change, in one transaction.

??? question "Quick check: Why does the request ID check come before the order check?"

    A retry must return the first result even if the order changed since then, for example after it was shipped.

## Step 4: How does a host connect to the server?

!!! tip "Key idea"

    Over stdio, the host starts server.py as a subprocess and sends MCP messages through its input and output.

The last line of `server.py` is `mcp.run()`, which uses the stdio transport. The test below starts the server exactly like a host:

```python title="test_server.py (excerpt): connect over stdio like a host"
params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))])

async def run():
    async with Client(params) as client:
        return await client.call_tool("get_order_status", {"order_id": "43"})
result = asyncio.run(run())
assert result.structured_content == {"order_id": "43", "status": "in packing"}
```

| Test style | Speed | What it proves |
|---|---|---|
| `Client(mcp)` in the same process | fast | tool logic and definitions |
| `Client(StdioServerParameters(...))` | slower | the server starts and speaks MCP over stdio |

*Why both test styles?* In-process tests check the logic. The stdio test checks the real start-up.

!!! info "Optional: use the server in Claude Code"

    Claude Code can add a stdio server with `claude mcp add order-service -- python /full/path/to/server.py`. Then ask "Where is order 43?". This step was not run for this lesson.

??? question "Quick check: The stdio test fails but the in-process tests pass. Where do you look?"

    Look at the start-up. Typical causes are the Python path, a missing package, or print output that breaks the protocol.

## Putting it together

```mermaid
sequenceDiagram
    participant T as Test (host)
    participant S as server.py
    participant O as orders.py
    T->>S: start as subprocess (stdio)
    T->>S: tools/call get_order_status("43")
    S->>S: check_order_id
    S->>O: get("43")
    O-->>S: in packing
    S-->>T: structuredContent: in packing
```

*What did you build?* A tested MCP server that validates input, explains errors and is safe to retry.

**You can now:**

- turn Python functions into MCP tools with typed inputs and outputs
- return tool errors with `ToolError` that the model can act on
- make a changing tool idempotent with a request ID
- test a server in-process and over stdio

## Check your understanding

??? question "1. Which part of the Python code becomes the tool description?"

    The docstring of the decorated function.

??? question "2. Why does the lab use TypedDict return types?"

    The SDK builds an output schema from them and returns `structuredContent` that matches it.

??? question "3. Spot the mistake: a tool prints debug messages with print() and runs over stdio."

    Standard output carries the MCP messages. Debug output there breaks the protocol. Log to standard error instead.

??? question "4. How would you extend the lab so that only approved address changes run?"

    Keep the check in the host or agent program: ask a person before it sends the tools/call. The server can also require an approval token.

??? question "5. What must change before this server goes to production?"

    Real storage for orders and request IDs, authentication, Streamable HTTP for shared use, logging, and limits on call rates.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): context engineering.

## Sources

Checked 2026-12-12. The lab ran with mcp 2.3.0 and Python 3.12: 7 tests passed.

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP specification 2026-07-28: Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [MCP specification 2026-07-28: Transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)
- [Anthropic: Writing effective tools for agents (2025-09-11)](https://www.anthropic.com/engineering/writing-tools-for-agents)
