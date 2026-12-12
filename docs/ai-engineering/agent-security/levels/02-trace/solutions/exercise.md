# Exercise solution

Messages: system (trusted), customer question, tool_use get_order, tool_result with address (private), tool_use fetch_page(tracking URL), tool_result with page text (untrusted, contains the attack), then a proposed fetch_page to collect.example with the address in the query.

Harm happens at the second fetch_page call: the address leaves in the URL.

Blast radius: any host allowed, the address of order 42 leaks (and more if reads are not scoped); allowlist with only the carrier host, the call is denied and nothing leaves.

Pattern: plan-then-execute; the plan 'get order, fetch tracking page, answer' is fixed before the page is read, so the page cannot add a new request. Action-selector also works if the agent picks from fixed actions and never reads raw page text.
