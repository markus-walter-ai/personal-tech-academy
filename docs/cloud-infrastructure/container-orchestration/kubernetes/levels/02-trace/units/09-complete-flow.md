# Trace the complete lifecycle

**Unit ID:** kubernetes-l2-09-complete-flow · **Time:** 25 min

[Previous: Running does not mean Ready](08-probes.md) · [Main chapter](../index.md) · [Exercises](../practice.md)

## Goal

Explain each component in the path from configuration to HTTP response.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Control path and data path"

    The control path manages desired and observed state. The data path carries application communication.

Your image is available in a registry. kubectl submits a Deployment to the API server. The API server stores its data in etcd. Controllers create the ReplicaSet and Pod objects. The scheduler assigns the Pods to Nodes. Each kubelet starts its assigned containers through the runtime. Controllers and network components maintain Service endpoint information. Clients then resolve the Service name and send requests to suitable Pods. These operations are independent control loops.

```mermaid
flowchart TD
    K[kubectl] --> A[API server and etcd]
    A -.-> C[Controllers]
    A -.-> S[Scheduler]
    A -.-> N[kubelet and runtime]
    N --> P[Pods]
    Client --> Service
    Service --> P
```

Dotted lines show management relationships. Client traffic uses the Service network rather than etcd.

## Check your understanding

The API accepted the Deployment. Name three later checks before you report success.

??? question "Show the answer"

    Check available replicas, ready Service endpoints and a successful application request.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Exercises](../practice.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/components/), accessed 2026-12-08. All scenario values are illustrative.
