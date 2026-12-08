# Describe the required result

**Unit ID:** kubernetes-l1-05-desired-state · **Time:** 20 min

[Previous: Cluster, Node and Pod](04-cluster-pods.md) · [Main chapter](../index.md) · [Next: Choose the simplest suitable platform](06-choose-platform.md)

## Goal

Explain reconciliation and the difference between a Deployment and a Service.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Reconciliation"

    Reconciliation is the repeated process of checking the current state against the desired state. A controller acts on a difference.

Your Deployment requires three Pods. You delete one of them during a lab. The desired replica count is still three. The ReplicaSet controller can create a replacement. The scheduler and kubelet still need to assign and start it. The Service provides a stable network entry point for matching Pods. It does not create missing Pods. A failed image download or unavailable Node can prevent the replacement from becoming ready.

```mermaid
flowchart LR
    D[Desired: 3] --> C[Controller]
    I[Current: 2] --> C
    C -->|Create Pod object| P[Replacement Pod]
```

The arrows show a simplified control loop. They do not show application requests.

## Check your understanding

Which object controls the desired replica count? Which object gives clients a stable entry point?

??? question "Show the answer"

    The Deployment manages the desired replicas through a ReplicaSet. The Service provides the network entry point.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Choose the simplest suitable platform](06-choose-platform.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/architecture/controller/), accessed 2026-12-08. All scenario values are illustrative.
