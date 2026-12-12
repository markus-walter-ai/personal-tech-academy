# Package the application

**Unit ID:** kubernetes-l1-03-containers · **Time:** 15 min

[Previous: Why several instances are not enough](02-many-instances.md) · [Main chapter](../index.md) · [Next: Cluster, Node and Pod](04-cluster-pods.md)

## Goal

Follow an image from build to execution.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Container image"

    A container image contains application files and the information needed to start the application.

Imagine that two servers have different Python versions. The Order Service may behave differently on each. Build one image with the required Python version, code and libraries. Publish it to a registry, which stores images. The container runtime on a Node downloads the image when necessary. It then starts a container. A tag such as v1 is a name for an image version. A tag can change. A digest identifies particular image content.

```mermaid
flowchart LR
    S[Code and dependencies] -->|Build| I[Image]
    I -->|Publish| R[Registry]
    R -->|Pull| T[Container runtime]
    T -->|Start| C[Container]
```

The arrows show separate operations. Building an image does not start a container.

## Check your understanding

Does Kubernetes build the Python image when you create a Deployment?

??? question "Show the answer"

    No. A build tool must produce the image first. Kubernetes uses an available image to run containers.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Cluster, Node and Pod](04-cluster-pods.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/containers/images/), accessed 2026-12-08. All scenario values are illustrative.
