# Choose the simplest suitable platform

**Unit ID:** kubernetes-l1-06-choose-platform · **Time:** 15 min

[Previous: Describe the required result](05-desired-state.md) · [Main chapter](../index.md) · [Exercises](../practice.md)

## Goal

Compare hosting options for three situations.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Operational overhead"

    Operational overhead is the work needed to maintain and operate a system.

A static website needs a place to serve files. One small internal API can run on a virtual machine or a managed container service. Twenty-five applications may benefit from shared deployment and monitoring functions. Kubernetes is one way to provide these functions. It also introduces cluster upgrades, network configuration, permissions and incident response. Compare the benefits with the extra work. A platform is useful only when it solves a real problem.

```mermaid
flowchart LR
    R[Application requirements] --> C[Compare options]
    C --> S[Static hosting]
    C --> V[Virtual machine or managed container service]
    C --> K[Kubernetes]
```

The arrows show alternative choices, not a required progression.

## Check your understanding

Does a team need Kubernetes because it uses Docker images?

??? question "Show the answer"

    No. Many platforms can run containers. Choose based on application and operational requirements.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Exercises](../practice.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/setup/production-environment/), accessed 2026-12-08. All scenario values are illustrative.
