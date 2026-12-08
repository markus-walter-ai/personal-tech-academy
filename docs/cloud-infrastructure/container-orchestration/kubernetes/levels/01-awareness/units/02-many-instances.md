# Why several instances are not enough

**Unit ID:** kubernetes-l1-02-many-instances · **Time:** 20 min

[Previous: From source code to a running service](01-one-server.md) · [Main chapter](../index.md) · [Next: Package the application](03-containers.md)

## Goal

Distinguish scaling, availability and load distribution.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Redundancy"

    Redundancy uses more than one resource or instance to reduce dependence on a single resource.

Assume that one Order Service instance can process 100 requests per second. Three instances can process 300 under ideal conditions. With one failure, only 200 remain. At a load of 240 requests per second, the remaining instances cannot handle all requests. A load balancer can direct new connections to suitable instances. It cannot create extra capacity on its own. If all instances share a failed server or database, redundancy may not help.

```mermaid
flowchart TD
    C[Client] --> LB[Load balancer]
    LB --> A[Instance A: 100 requests/s]
    LB --> B[Instance B: 100 requests/s]
    LB --> D[Instance C: 100 requests/s]
```

The arrows show possible request destinations. They do not mean that each request goes to all instances.

## Check your understanding

How much ideal capacity remains after one instance fails? Is that enough for 240 requests per second?

??? question "Show the answer"

    200 requests per second. No. Plan spare capacity and separate failure domains.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Package the application](03-containers.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/), accessed 2026-12-08. All scenario values are illustrative.
