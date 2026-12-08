# Follow a controller's work

**Unit ID:** kubernetes-l2-03-controller · **Time:** 25 min

[Previous: Separate cluster data from application data](02-api-server-etcd.md) · [Main chapter](../index.md) · [Next: Find a suitable Node](04-scheduler.md)

## Goal

Explain why a Deployment manages a ReplicaSet instead of starting containers itself.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Controller"

    A controller observes API objects and requests changes to reach a desired state.

Suppose version v1 has three Pods. A new Deployment template specifies version v2. The Deployment controller can create a new ReplicaSet. During a rolling update, old and new ReplicaSets can exist together. Each ReplicaSet manages its own matching Pods. If a v2 Pod disappears, its ReplicaSet controller can replace it. The scheduler chooses a Node for a new Pod, and the kubelet starts it.

```mermaid
flowchart TD
    D[Deployment] --> R1[ReplicaSet v1]
    D --> R2[ReplicaSet v2]
    R1 --> P1[Old Pods]
    R2 --> P2[New Pods]
```

The arrows show management. A rolling update changes replica counts over time.

## Check your understanding

Does the Deployment controller directly start the NGINX process?

??? question "Show the answer"

    No. Controllers update API objects. The scheduler and node components handle placement and execution.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Find a suitable Node](04-scheduler.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), accessed 2026-12-08. All scenario values are illustrative.
