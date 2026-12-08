# Choose a workload object

**Unit ID:** kubernetes-l2-06-workload-types · **Time:** 20 min

[Previous: Start and restart a container](05-kubelet.md) · [Main chapter](../index.md) · [Next: Follow a request to the Order Service](07-service-networking.md)

## Goal

Select the right object for long-running services and finite jobs.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Workload"

    A workload is an application or task that runs in the cluster.

The Order API should remain available. A database member may need a stable name and storage. A data import should finish once. A daily report should run on a schedule. A node log collector should run on eligible Nodes. Select a Deployment, StatefulSet, Job, CronJob and DaemonSet for those requirements. A StatefulSet can give database members stable identities and storage claims. It does not implement database replication or backups.

```mermaid
flowchart LR
    A[Continuous API] --> D[Deployment]
    B[Stable database member] --> S[StatefulSet]
    C[Finite import] --> J[Job]
    E[Daily report] --> CJ[CronJob]
    F[Node collector] --> DS[DaemonSet]
```

Each arrow shows a typical workload choice. It does not imply a relationship between the workload objects.

## Check your understanding

Which object runs a one-time migration to completion?

??? question "Show the answer"

    A Job is a suitable choice. The application still needs safe migration and retry behavior.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Follow a request to the Order Service](07-service-networking.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/), accessed 2026-12-08. All scenario values are illustrative.
