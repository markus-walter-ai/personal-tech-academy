# Send an object to the cluster

**Unit ID:** kubernetes-l2-01-api-object · **Time:** 20 min

[Main chapter](../index.md) · [Main chapter](../index.md) · [Next: Separate cluster data from application data](02-api-server-etcd.md)

## Goal

Read an API object and separate its desired and observed state.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: API object"

    An API object is a record that describes a resource in Kubernetes.

Imagine a Deployment with spec.replicas equal to 3 and status.readyReplicas equal to 1. The first field describes the desired count. The second reports the observed ready count. A change to a manifest file in Git is not a change to the API object. A client such as kubectl must send the desired configuration. The API response can confirm the operation before the workload becomes ready.

```mermaid
flowchart LR
    F[Manifest in Git] --> K[kubectl]
    K --> A[API server]
    A --> O[API object: spec and status]
```

The arrows show the submission of desired configuration. Controllers and node agents update observed state through the API.

## Check your understanding

Which field shows the desired number of replicas? Which shows how many are ready?

??? question "Show the answer"

    spec.replicas shows the desired number. status.readyReplicas shows the observed ready count.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Separate cluster data from application data](02-api-server-etcd.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/working-with-objects/), accessed 2026-12-08. All scenario values are illustrative.
