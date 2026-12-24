# Exercise solution: Decide the architecture for a charging network

| Part | Solution | Deciding reason | Rejected option |
|---|---|---|---|
| Release | direct call with a time limit | the driver waits | event: needs a second path for the answer |
| Power values | stream, key `stationId` | 500 records per second, read again | queue: deletes processed messages |
| End of charging | event bus, one queue per team | three independent teams | direct calls: the sender must know all teams |

Prices: the release depends on one service. The stream needs capacity planning. The events need shared formats and tracing.

**Decision record for the end of charging**

- Context: billing, app and statistics react to the end of charging. Three teams own them.
- Decision: publish `ChargingFinished` to an event bus, with one queue per team.
- Options considered: three direct calls; one shared queue.
- Consequences: teams fail and release independently. Data is correct after a delay.
- Required: outbox, one invoice per charging session through a unique session number, dead-letter queues.
- Revisit when: one team owns all receivers, or bills must be shown before the driver leaves.
