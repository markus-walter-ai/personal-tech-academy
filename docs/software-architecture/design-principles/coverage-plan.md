# Architecture principles: curriculum plan

This page is the plan for the architecture principles curriculum. It lists which topics and levels exist, which are planned and what each one will teach. It is a planning page, not a lesson. Start learning with [Level 1](levels/01-understand/index.md).

Status on 2026-12-12: only the overview topic's Level 1 exists. Every other row is **planned**. The separate topic event-driven architecture was added on 2026-12-24.

## Topic map

```mermaid
flowchart TD
    O[Design principles<br/>overview] --> M[Modularity]
    O --> R[Resilience]
    O --> D[Data consistency]
    O --> S[Scalability]
    O --> E[Evolvability]
    class O service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*How is the curriculum organized?* One overview topic gives the big picture and the decisions. Five principle families each get their own topic with deeper levels.

| Topic | Kind | Levels | Status |
|---|---|---|---|
| Design principles (this topic) | overview | 1 Understand, 3 Decide | Level 1 available, Level 3 planned |
| Modularity | principle family | 1, 2, 4 | planned |
| Resilience | principle family | 1, 2, 4, 5 | planned |
| Data consistency | principle family | 1, 2, 4 | planned |
| Scalability | principle family | 1, 2 | planned |
| Evolvability | principle family | 1, 2 | planned |

## Learning order

1. Overview, Level 1: six principles with one growing Order Service example.
2. Level 1 of each family, in this order: modularity, resilience, data consistency, scalability, evolvability.
3. Level 2 of each family: trace the mechanisms with real data and failures.
4. Overview, Level 3 Decide: compare, combine and choose. Needs Level 2 of every family.
5. Optional Build and Operate levels: resilience first, then modularity and data consistency.

## Scope per topic

Essential items are taught in a lesson step with key idea, visual, example and check. Recognition items are named once with a one-line meaning. Deferred items belong to a later level or another topic.

### Design principles (overview)

| Item | Scope | Planned location |
|---|---|---|
| Six core principles and their costs | Essential | Level 1 (available) |
| Trade-offs between principles, for example simplicity against resilience | Essential | Level 3 |
| The same principle in different contexts: backend and embedded | Essential | Level 3, plus optional unit |
| Combining families, for example idempotency with an outbox | Essential | Level 3 |
| Architecture decision record | Essential | Level 3 |
| Architecture style: event-driven | Linked | [Event-driven architecture](../event-driven-architecture/index.md), Levels 1 to 3 |
| Architecture styles: modular monolith, microservices | Deferred | later topic |

### Modularity

| Item | Scope | Planned location |
|---|---|---|
| Cohesion and coupling | Essential | Level 1 |
| Information hiding and small interfaces | Essential | Level 1 |
| Dependency direction (dependency inversion) | Essential | Level 1, traced in Level 2 |
| Layers and ports and adapters (hexagonal) | Essential | Level 2 |
| Module boundaries in a Python service | Essential | Level 4 |
| Domain-driven design vocabulary | Recognition | Level 2 |

### Resilience

| Item | Scope | Planned location |
|---|---|---|
| Timeouts | Essential | Level 1 |
| Retries with backoff and jitter | Essential | Level 1, traced in Level 2 |
| Idempotency, deeper than the overview | Essential | Level 2 |
| Circuit breaker and bulkhead | Essential | Level 2 |
| Graceful degradation | Essential | Level 1 |
| Resilience lab with fault injection | Essential | Level 4 |
| Alerting and recovery in production | Essential | Level 5 |
| Chaos engineering | Recognition | Level 5 |

### Data consistency

| Item | Scope | Planned location |
|---|---|---|
| Single source of truth | Essential | Level 1 |
| Transactions and their limits across services | Essential | Level 1 |
| Eventual consistency | Essential | Level 1, traced in Level 2 |
| Transactional outbox | Essential | Level 2, built in Level 4 |
| Saga with compensation | Essential | Level 2 |
| Consensus algorithms | Deferred | out of scope |

### Scalability

| Item | Scope | Planned location |
|---|---|---|
| Stateless instances, deeper than the overview | Essential | Level 1 |
| Caching and cache invalidation | Essential | Level 1, traced in Level 2 |
| Partitioning (sharding) | Essential | Level 2 |
| Asynchronous work with queues | Essential | Level 1 |
| Backpressure | Essential | Level 2 |
| Kubernetes autoscaling | Recognition | [Kubernetes Level 5](../../cloud-infrastructure/container-orchestration/kubernetes/levels/05-operate/index.md) |

### Evolvability

| Item | Scope | Planned location |
|---|---|---|
| Backward and forward compatibility | Essential | Level 1 |
| API versioning | Essential | Level 1, traced in Level 2 |
| Expand and contract for schema changes | Essential | Level 2 |
| Feature flags | Essential | Level 2 |
| External configuration | Essential | Level 1 |

### Linked, not repeated

| Item | Canonical topic |
|---|---|
| Security by design, least privilege | [Identity and access management](../../security/iam/index.md) |
| Service identity between components | [Machine-to-machine authentication](../../security/iam/m2m-auth/index.md) |
| Observability and incident response | planned topic: incident management |

## Backend and embedded: first comparison

Most principles are the same in both worlds. The context changes how you apply them. This table is the starting point for the planned Level 3 step; its sources are not yet checked.

| Group | Principles | What changes in embedded systems |
|---|---|---|
| Same goal, same idea | separation of concerns, cohesion, loose coupling, information hiding, small interfaces, testability, keep it simple | Nothing in the goal. A hardware abstraction layer is the embedded form of dependency inversion. |
| Same goal, other mechanism | scaling, fault handling, timing, updates, resource use | Hardware is fixed, so you budget memory and CPU instead of adding instances. A watchdog and a safe state replace restarting an instance. Deadlines must be met every time, not on average. Updates go over the air to devices that run for many years. |
| Limited or reversed | stateless instances, automatic retries, eventual consistency, building only what you need today, dynamic memory | Devices are stateful by nature. Repeating a command to a motor or valve can be dangerous. A control loop needs the current value, not an eventual one. Hardware variants must be planned early. Safety rules often forbid dynamic memory after start-up. |

## Sources

Checked 2026-12-12 for the backend scope. The embedded comparison is a draft; its sources follow with the Level 3 research.

- [Azure Architecture Center: design principles](https://learn.microsoft.com/azure/architecture/guide/design-principles/)
- [AWS Well-Architected: reliability design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-design-principles.html)
