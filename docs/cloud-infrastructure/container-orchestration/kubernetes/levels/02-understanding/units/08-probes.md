# Running does not mean Ready

**Unit ID:** kubernetes-l2-08-probes · **Time:** 20 min

[Previous: Follow a request to the Order Service](07-service-networking.md) · [Main chapter](../index.md) · [Next: Trace the complete lifecycle](09-complete-flow.md)

## Goal

Choose health checks with different purposes.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Probe"

    A probe is a health check that the kubelet performs on a container.

Imagine that the Order Service needs 45 seconds to start. A startup probe can delay readiness and liveness checks until startup succeeds. A readiness probe checks whether it can accept normal traffic. A liveness probe checks whether a restart is necessary. A temporary database failure may prevent the service from accepting requests. If a restart cannot fix the database failure, do not make that failure cause unnecessary restarts.

```mermaid
flowchart TD
    A[Application starts] --> S[Startup check]
    S --> R[Readiness checks]
    S --> L[Liveness checks]
    R -->|Ready| T[Normal traffic]
    L -->|Failure threshold| C[Restart container]
```

After a successful startup check, readiness and liveness have separate purposes.

## Check your understanding

Which check should remove a temporarily unavailable application from normal traffic without requiring a restart?

??? question "Show the answer"

    Readiness. Liveness is for failures that need a container restart.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Trace the complete lifecycle](09-complete-flow.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/pods/probes/), accessed 2026-12-08. All scenario values are illustrative.
