# Quiz solutions

- event-driven-architecture-l1-command-event: A command tells one known receiver what to do, for example `SendInvoice`. An event states a fact, for example `OrderPlaced`. Each receiver decides how to react.
- event-driven-architecture-l1-bus-queue: The bus decides who gets the event. The queue stores it until that receiver has time. One slow or failed receiver does not affect the others.
