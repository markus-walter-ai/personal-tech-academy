# Exercise solution

Status: request {method: tools/call, params: {name: get_order_status, arguments: {order_id: "43"}}}; result content text plus structuredContent {order_id: "43", status: "in packing"}, isError false.

Order 999: result with isError true and text "Order 999 not found. Ask the customer to check the number." Unknown tool get_invoice: JSON-RPC error, for example code -32602, for the host to fix.

Retry: both calls return {order_id: "43", address: "...", changed: true}; the server finds req-7 on the second call and changes nothing.

Transport: stdio for one developer, the host starts the server locally. Streamable HTTP for a shared server, with authentication on every connection and Origin validation; a local HTTP server binds to 127.0.0.1.
