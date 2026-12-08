# Workloads

A workload is an application or task that runs in Kubernetes. Choose its management object according to the required lifecycle.

!!! note "Definition: Lifecycle"

    The lifecycle describes how a workload starts, runs, changes and stops.

The Order API should run continuously. A Deployment maintains replaceable Pods. A data import should finish after processing its input. A Job is suitable for that task. A StatefulSet is useful when Pods need stable names or storage claims. It does not provide application-level database replication or backup by itself.

| Object | Typical example |
|---|---|
| Deployment | Order API |
| StatefulSet | Database members |
| Job | One-time data import |
| CronJob | Scheduled report |
| DaemonSet | Log collector on eligible Nodes |

```mermaid
flowchart LR
    A[Long-running API] --> D[Deployment]
    B[Stable identity] --> S[StatefulSet]
    C[Finite task] --> J[Job]
```

The arrows represent workload choices, not communication.

Read the detailed explanation in [Level 2](../levels/02-understanding/index.md) and apply a Deployment in [Level 3](../levels/03-implementation/index.md).

This subtopic is an overview. Its separate five-level curriculum is not yet available.

Sources: [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) and [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/), accessed 2026-12-08.
