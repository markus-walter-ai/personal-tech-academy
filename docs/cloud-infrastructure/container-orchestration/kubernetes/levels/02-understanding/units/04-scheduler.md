# Find a suitable Node

**Unit ID:** kubernetes-l2-04-scheduler · **Time:** 20 min

[Previous: Follow a controller's work](03-controller.md) · [Main chapter](../index.md) · [Next: Start and restart a container](05-kubelet.md)

## Goal

Use resource requests to explain a placement decision.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Scheduling"

    Scheduling selects a suitable Node for a Pod that has no assigned Node.

A Pod requests 250m CPU and 128Mi memory. Node A has 300m CPU and 64Mi memory available for requests. Node B has 200m CPU and 512Mi memory available for requests. Neither Node fits. The scheduler cannot solve this by choosing the Node with the lowest observed CPU use. It must consider resource requests and other placement constraints. Look at scheduling events for the reason.

```mermaid
flowchart LR
    P[Pod: 250m CPU and 128Mi] --> S[Scheduler]
    S -. Not enough memory .-> A[Node A]
    S -. Not enough CPU .-> B[Node B]
```

The dotted arrows show rejected candidates. The Pod remains unassigned in this example.

## Check your understanding

Would Node B fit if the Pod requested only 150m CPU?

??? question "Show the answer"

    Yes, under these simplified resource assumptions. Other scheduling constraints can still prevent assignment.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Start and restart a container](05-kubelet.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/), accessed 2026-12-08. All scenario values are illustrative.
