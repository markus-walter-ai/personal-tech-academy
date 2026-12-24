# Interview solution

Delivery itself is at least once, so I combine several parts. An outbox stores the order and the event in one transaction. A queue keeps the message until the worker deletes it after success. The worker is idempotent through a unique order number. Messages that keep failing go to a dead-letter queue with an alarm, and someone repairs them.
