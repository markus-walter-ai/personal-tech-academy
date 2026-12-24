# Exercise solution: Trace four failures

- Case A: The messages wait in the queue. The service processes them later. SQS keeps messages for four days by default, so two hours are safe.
- Case B: Without protection, two cleaning jobs exist. With a unique booking number, the second insert fails and is ignored.
- Case C: A transactional outbox. The event is stored with the booking and published later.
- Case D: A version number per booking, so the late `RoomBooked` is ignored. Ordered delivery with one group per booking also works.
