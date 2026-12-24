# Quiz solutions

- event-driven-architecture-l2-redelivery: After the visibility timeout, the message becomes visible again and another worker receives it. The unique order number in the database stops a second invoice.
- event-driven-architecture-l2-outbox: It repairs a crash between saving the order and publishing the event. It does not prevent duplicates, because the publisher can send an event twice. Receivers must be idempotent.
