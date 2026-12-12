# Follow a request to the Order Service

**Unit ID:** kubernetes-l2-07-service-networking · **Time:** 25 min

[Previous: Choose a workload object](06-workload-types.md) · [Main chapter](../index.md) · [Next: Running does not mean Ready](08-probes.md)

## Goal

Separate name resolution, Service configuration and the network path.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: EndpointSlice"

    An EndpointSlice contains endpoint addresses, ports and conditions for a Service.

Assume the Service order-service has virtual address 10.96.5.20 and port 80. Pod A listens on 10.244.1.8:8000. Pod B listens on 10.244.2.9:8000. DNS resolves the Service name. The Service network then sends a connection to a suitable endpoint. A wrong label selector can remove all matching endpoints even when DNS works. The endpoint records describe the network destinations; they do not carry the HTTP traffic.

```mermaid
flowchart LR
    C[Client] -->|Resolve name| DNS[DNS]
    C -->|Connect to port 80| S[Service network]
    S -->|Port 8000| A[Pod A]
    S -->|Port 8000| B[Pod B]
    E[EndpointSlices] -. Configuration .-> S
```

The solid arrows represent network requests. The dotted arrow represents endpoint information.

## Check your understanding

DNS returns an address. Does that prove that the Order application can respond?

??? question "Show the answer"

    No. Check endpoints, network access and the actual HTTP response.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Running does not mean Ready](08-probes.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/), accessed 2026-12-08. All scenario values are illustrative.
