# Exercise solution

Save the order and the pending email task together. Confirm the order after that transaction succeeds. A worker sends the email later. A repeated request with the same key returns the existing order.

```mermaid
flowchart LR
    C[Client] -->|Key K123| O[Order Service]
    O -->|Save order 42, key and pending email| D[(Database)]
    D -->|Read pending email| W[Worker]
    W --> E[Email provider]
```

The client request can succeed even if the provider is unavailable. The worker must retry safely and track pending tasks. The database must protect against concurrent duplicate keys. Two costs are extra storage and background processing logic. Delayed email is a business trade-off. This is a conceptual exercise; it does not prove that an implementation works.
