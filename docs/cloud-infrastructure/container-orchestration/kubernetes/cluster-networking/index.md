# Cluster networking

Each Pod has a network address. A replacement Pod can have a different address. A Service gives clients a stable entry point.

!!! note "Definition: Service"

    A Service provides a network entry point for suitable application endpoints.

!!! note "Definition: EndpointSlice"

    An EndpointSlice contains endpoint addresses, ports and conditions for a Service.

In the Order Service example, the client resolves order-service through DNS (Domain Name System). DNS returns the Service address. The service network then routes a connection to a suitable Pod.

```mermaid
flowchart LR
    C[Client Pod] --> DNS[DNS]
    C --> S[Service network]
    S --> A[Order Pod A]
    S --> B[Order Pod B]
    E[EndpointSlices] -. Endpoint information .-> S
```

DNS and application traffic are separate. The endpoint records describe possible destinations. They do not forward packets.

A NetworkPolicy restricts selected network communication. A supporting network implementation must enforce it. A policy object alone does not prove that the restriction works.

Read [Level 2](../levels/02-understanding/index.md) for the full request path and [Level 3](../levels/03-implementation/index.md) for a Service test.

This subtopic is an overview. Its separate five-level curriculum is not yet available.

Sources: [Services](https://kubernetes.io/docs/concepts/services-networking/service/), [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) and [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/), accessed 2026-12-08.
