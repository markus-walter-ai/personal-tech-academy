# Cluster, Node and Pod

**Unit ID:** kubernetes-l1-04-cluster-pods · **Time:** 20 min

[Previous: Package the application](03-containers.md) · [Main chapter](../index.md) · [Next: Describe the required result](05-desired-state.md)

## Goal

Count Nodes, Pods and containers in a concrete example.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Pod"

    A Pod is a unit that Kubernetes assigns to one Node. It contains one or more related containers.

Suppose Node A runs two Order Pods. One Pod also has a helper container. Node B runs another Order Pod. You have two worker Nodes, three Pods and four containers. Kubernetes assigns all containers of one Pod to the same Node. The containers share the Pod's network environment. The two containers in the first Pod can communicate through localhost. If they need to scale independently, separate Pods are usually a better choice.

```mermaid
flowchart TD
    subgraph A[Node A]
      P1[Pod 1: Order and helper]
      P2[Pod 2: Order]
    end
    subgraph B[Node B]
      P3[Pod 3: Order]
    end
```

The outer boxes represent computers. The inner boxes represent Pods. The control plane is not shown.

## Check your understanding

Can the helper container in Pod 1 run on Node B while its Order container stays on Node A?

??? question "Show the answer"

    No. A Pod has one Node assignment. Its containers run together on that Node.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Describe the required result](05-desired-state.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/pods/), accessed 2026-12-08. All scenario values are illustrative.
