# Kubernetes reference library

Kubernetes manages containerized applications. The control plane stores and reconciles the desired state. Nodes run the application containers. The Service network gives clients access to suitable Pods.

Use the five chapters as a continuous learning path. Each chapter contains the main explanation, diagrams, definition boxes, checks and optional practice.

| Level | What you will learn |
|---|---|
| [1 – Understand](levels/01-understand/index.md) | Why Kubernetes exists and what the main objects do |
| [2 – Trace](levels/02-trace/index.md) | How the API, controllers, scheduler, kubelet and network cooperate |
| [3 – Decide](levels/03-decide/index.md) | Design and evaluate an enterprise platform |
| [4 – Build](levels/04-build/index.md) | Deploy, test, scale and update an application |
| [5 – Operate](levels/05-operate/index.md) | Diagnose incidents, plan capacity and protect workloads |

## Architecture

```mermaid
flowchart TD
    K[kubectl] --> API[API server]
    API <--> E[(etcd)]
    API <--> C[Controllers]
    API <--> S[Scheduler]
    API <--> N[kubelet]
    N --> R[Container runtime]
    R --> P[Pods]
    Client --> Service
    Service --> P
```

Management requests use the API. Application traffic follows the Service network path. The diagram is a simplified representation, not a synchronous call chain.

## Optional topic overviews

[Workloads](workloads/index.md) · [Cluster networking](cluster-networking/index.md) · [Production operations](operations/index.md) · [Security](security/index.md)

These overviews link to the main five levels. Separate five-level curricula for each subtopic are still planned.

[Practical starter course](course/01-cluster.md) · [Reference guide](reference-guide.md)

Source: [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/), accessed 2026-12-08.
