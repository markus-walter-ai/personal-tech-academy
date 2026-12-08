# Production operations

Operating Kubernetes means keeping applications useful to customers. The number of running Pods is only one part of this task.

!!! note "Definition: Service Level Objective (SLO)"

    An SLO is a target for a measurement of service behavior over a specified period.

Suppose the Order API returns more HTTP errors after a release. Check the error rate, the release time, Pod readiness, events and logs. Inspect Service endpoints. Select a mitigation only after you have evidence. Verify customer recovery after the change.

```mermaid
flowchart LR
    A[Customer errors] --> B[Collect evidence]
    B --> C[Mitigate]
    C --> D[Verify recovery]
```

The arrows show a possible incident response sequence. A mitigation reduces impact. It does not necessarily remove the original cause.

Plan spare capacity and safe updates. A Horizontal Pod Autoscaler changes a replica count based on metrics. It does not create Nodes by itself. A PodDisruptionBudget limits certain voluntary evictions, not every failure.

Read the worked incident and scaling calculation in [Level 4](../levels/04-production/index.md).

This subtopic is an overview. Its separate five-level curriculum is not yet available.

Sources: [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/), [HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) and [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/), accessed 2026-12-08.
