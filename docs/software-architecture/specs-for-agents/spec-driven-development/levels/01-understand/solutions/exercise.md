# Exercise solution

Open questions: Until when is a change allowed? Who may change it? Does the customer get a confirmation?

ORD-021: When the customer changes the address of an order that is not shipped, the Order Service shall store the new address.

ORD-022: If the order is already shipped, then the Order Service shall reject the change with status 409.

NFR-020: 95 % of address changes finish within 300 ms at 20 requests per second. Checked by: load test `address`.
