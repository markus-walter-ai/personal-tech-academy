# Start and restart a container

**Unit ID:** kubernetes-l2-05-kubelet · **Time:** 20 min

[Previous: Find a suitable Node](04-scheduler.md) · [Main chapter](../index.md) · [Next: Choose a workload object](06-workload-types.md)

## Goal

Distinguish a container restart from a replacement Pod.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: kubelet"

    The kubelet manages the execution of the Pods assigned to its Node.

The scheduler assigns a Pod to Node B. The kubelet observes the assignment and asks the container runtime to start the container. Suppose the Python process exits with an error. The kubelet can restart its container according to the restart policy. The Pod identity can stay the same. If the entire Pod disappears, its controller may create a new Pod. The new Pod can have a different name, identity and address.

```mermaid
flowchart TD
    P[Assigned Pod] --> K[kubelet]
    K --> R[Container runtime]
    R --> C[Container process]
    C -. Runtime status .-> K
```

The arrows show execution on a Node. The status arrow is a simplified representation of observation.

## Check your understanding

Does a higher restart count prove that Kubernetes replaced the whole Pod?

??? question "Show the answer"

    No. A container can restart inside the same Pod. Check the Pod identity and container status.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Choose a workload object](06-workload-types.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/components/), accessed 2026-12-08. All scenario values are illustrative.
