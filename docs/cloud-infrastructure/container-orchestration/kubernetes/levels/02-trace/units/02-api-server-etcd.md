# Separate cluster data from application data

**Unit ID:** kubernetes-l2-02-api-server-etcd · **Time:** 20 min

[Previous: Send an object to the cluster](01-api-object.md) · [Main chapter](../index.md) · [Next: Follow a controller's work](03-controller.md)

## Goal

Explain the roles of the API server and etcd.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: etcd"

    etcd is a distributed key-value database that stores Kubernetes API data.

Your Deployment says that three Order Pods should run. That record belongs to Kubernetes. The actual orders belong to the Order Service database. The API server reads and writes cluster records in etcd. Application code normally sends order queries to its own database instead. A backup of etcd can help recover cluster state. It cannot recover an external database's contents.

```mermaid
flowchart LR
    K[kubectl] --> A[API server]
    A <--> E[(etcd)]
    Client --> Order[Order Service]
    Order <--> DB[(Order database)]
```

The upper path manages Kubernetes. The lower path handles application data. The two databases have different purposes.

## Check your understanding

If etcd is restored, are all customer orders automatically restored?

??? question "Show the answer"

    No. Protect the Order Service database separately.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Follow a controller's work](03-controller.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/components/), accessed 2026-12-08. All scenario values are illustrative.
