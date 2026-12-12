# Exercise solution

Problems: query and update are far too powerful and allow any read or change; four small getters force several calls for one question; names like get_order do not say when to use them.

Better set: get_order_status(order_id) "Return the shipping status of one order. Use it when a customer asks where an order is."; change_delivery_address(order_id, new_address, request_id) "Change the address of an order that is not shipped yet."; list_customer_orders(customer_id) "List the last 10 orders of a customer."

Errors: "Order 999 not found. Ask the customer to check the number."; "Order 42 is already shipped. The address can no longer change."; "Customer 77 has no orders."

MCP: the three functions are tools. A read-only view order://{id} can be a resource for the host. A template "summarize this order for a customer" can be a prompt.
