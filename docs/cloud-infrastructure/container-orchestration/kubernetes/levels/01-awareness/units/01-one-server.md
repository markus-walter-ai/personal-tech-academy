# From source code to a running service

**Unit ID:** kubernetes-l1-01-one-server · **Time:** 15 min

[Main chapter](../index.md) · [Main chapter](../index.md) · [Next: Why several instances are not enough](02-many-instances.md)

## Goal

Explain the difference between a program, a process and a server.

This optional unit gives you a focused example. The main chapter introduces the required concepts. You do not need a cluster.

## Explanation

!!! note "Definition: Program and process"

    A program is code that describes instructions. A process is a running instance of a program.

You have a Python Order Service in Git. That code cannot answer HTTP requests until a process runs it. The process listens on port 8000. A server provides CPU time, memory and networking for the process. A service manager can start it after a reboot. If the server itself fails, a local service manager cannot provide a second server.

```mermaid
flowchart LR
    Git[Source code] -->|Start application| P[Process on server]
    C[Client] -->|HTTP port 8000| P
    P -->|Response| C
```

The first arrow shows application startup. The other arrows show a request and its response.

## Check your understanding

Does the source code in Git make the API available?

??? question "Show the answer"

    No. A server needs to run the application process. Clients also need network access to the listening port.

## Next step

Explain the example in your own words. Draw the diagram without looking at it.

[Next: Why several instances are not enough](02-many-instances.md)

## Source

[Kubernetes documentation](https://kubernetes.io/docs/concepts/overview/), accessed 2026-12-08. All scenario values are illustrative.
