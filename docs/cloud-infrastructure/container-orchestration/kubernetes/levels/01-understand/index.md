# Kubernetes: Understand

## What it is

Kubernetes runs containers on a group of machines and keeps them running. You describe what you want, for example "three copies of the Order Service". Kubernetes places the copies, restarts them when they fail and gives them a stable address. It is the most common platform for running many containerized services.

!!! tip "Key idea"

    You declare the desired state, and Kubernetes keeps working to make the cluster match it.

## Overview

```mermaid
flowchart TD
    Y[You: manifest] --> A[Kubernetes API]
    A --> C[Controllers]
    C --> P[Pods on Nodes]
    S[Service] --> P
    class Y caller
    class A,C service
    class P ok
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which parts work together?* You send a description, controllers create Pods on machines, and a Service makes them reachable.

**Your path through this lesson** (35 minutes, no installation needed)

1. What problem does Kubernetes solve? (5 min)
2. Where does my application run? (6 min)
3. How does Kubernetes keep it running? (7 min)
4. How do I tell Kubernetes what I want? (7 min)
5. How do other applications find it? (5 min)
6. What happens when something fails? (5 min)

You need [Container basics](../../../../containers/index.md). **Example used in this lesson:** the fictional Order Service runs as three copies.

## Step 1: What problem does Kubernetes solve?

!!! tip "Key idea"

    With many containers on many machines, someone must decide placement, replace failures and route traffic, and Kubernetes automates that.

One Order Service container on one server is easy. Three copies on three servers raise questions. Which server has room? Who restarts a crashed copy? How do clients find the copies?

!!! note "Definition: Orchestration"

    Orchestration is the automatic placement, start, restart, scaling and connection of many containers.

| Task | By hand | With Kubernetes |
|---|---|---|
| choose a server | you check free capacity | the scheduler decides |
| restart a crashed copy | you notice and restart | a controller replaces it |
| route traffic | you update a load balancer | a Service follows the copies |

*What does Kubernetes take over?* Placement, replacement and routing.

!!! warning "Not always worth it"

    A static website or one small API is often simpler on static hosting, a VM or a managed container service. Kubernetes itself needs operating.

??? question "Quick check: What problem does Kubernetes solve?"

    It orchestrates many containers on many machines: placement, restarts, scaling and stable network access, from a declared desired state.

## Step 2: Where does my application run?

!!! tip "Key idea"

    Containers run inside Pods, and Pods run on Nodes, which are the machines of the cluster.

!!! note "Definition: Node"

    A Node is one machine, physical or virtual, in a Kubernetes cluster. The cluster is the group of Nodes plus the control plane that manages them.

!!! note "Definition: Pod"

    A Pod is the smallest unit Kubernetes runs. It holds one or more containers that share network and storage.

```mermaid
flowchart TD
    N1[Node 1] --> P1[Pod: order-1]
    N2[Node 2] --> P2[Pod: order-2]
    N2 --> P3[Pod: order-3]
    class P1,P2,P3 ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Where do the three copies run?* As three Pods spread over two Nodes.

Usually one Pod holds one application container. A second container in the same Pod is for a close helper, for example a log shipper.

??? question "Quick check: Is a Pod the same as a container?"

    No. A Pod is a wrapper that can hold one or more containers, and Kubernetes schedules the Pod as a whole.

## Step 3: How does Kubernetes keep it running?

!!! tip "Key idea"

    A controller compares the desired state with the current state and acts on every difference.

!!! note "Definition: Desired state"

    The desired state is what you asked for. **Example:** "3 Pods of the Order Service".

!!! note "Definition: Controller"

    A controller is a loop that watches objects and changes the cluster until the current state matches the desired state.

| Moment | Desired | Current | Controller does |
|---|---|---|---|
| start | 3 | 0 | creates 3 Pods |
| Node 2 fails | 3 | 1 | creates 2 replacements |
| you change to 5 | 5 | 3 | creates 2 more |

*How does the controller react?* It closes the gap, every time, whatever caused it.

<div class="academy-widget" data-academy-widget="reconciliation">
  <h3>Try it: Reconciliation</h3>
  <p>Change the desired number of Pods. Simulate a missing Pod and then a replacement.</p>
  <p class="academy-fallback">Example: The desired count is 3. If 1 Pod disappears, the current count is 2. A controller can request a replacement.</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

??? question "Quick check: Does Kubernetes guarantee high availability?"

    No. It replaces Pods. It also needs enough Nodes across failure zones and an application that runs in several copies.

## Step 4: How do I tell Kubernetes what I want?

!!! tip "Key idea"

    You write the desired state in a manifest and send it to the Kubernetes API, usually with kubectl.

!!! note "Definition: Manifest"

    A manifest is a YAML file that describes Kubernetes objects. `kubectl apply -f file.yaml` sends it to the cluster.

!!! note "Definition: Deployment"

    A Deployment is an object that keeps a number of identical Pods running and updates them step by step.

```yaml title="YAML manifest: Order Service Deployment"
apiVersion: apps/v1
kind: Deployment
metadata: {name: order-service}
spec:
  replicas: 3
  selector: {matchLabels: {app: order-service}}
  template:
    metadata: {labels: {app: order-service}}
    spec:
      containers:
        - name: web
          image: registry.example.com/shop/order-service:1.4
          ports: [{containerPort: 8080}]
```

| Field | Means |
|---|---|
| `replicas: 3` | desired number of Pods |
| `selector`, `labels` | which Pods belong to this Deployment |
| `image` | which container image to run |

*What does the manifest say?* Three Pods with the label `app: order-service`, each running the image.

??? question "Quick check: You change replicas from 3 to 5 and apply again. What happens?"

    The desired state changes to 5. The controller creates two more Pods.

## Step 5: How do other applications find it?

!!! tip "Key idea"

    A Service gives a changing set of Pods one stable name and address.

Pods come and go, and each new Pod gets a new address. Billing Service cannot track them.

!!! note "Definition: Service"

    A Service is a stable name and address in front of all Pods with matching labels. **Example:** `order-service` selects `app: order-service`.

```yaml title="YAML manifest: Order Service Service"
apiVersion: v1
kind: Service
metadata: {name: order-service}
spec:
  selector: {app: order-service}
  ports: [{port: 80, targetPort: 8080}]
```

| Caller sends to | Arrives at |
|---|---|
| `http://order-service/orders/42` | one of the three ready Pods, port 8080 |

*How does Billing reach the Pods?* Through the Service name; Kubernetes forwards to a ready Pod.

??? question "Quick check: Why does an application with a Deployment often need a Service?"

    Pod addresses change. The Service gives clients one stable entry point.

## Step 6: What happens when something fails?

!!! tip "Key idea"

    Probes tell Kubernetes whether a Pod is ready for traffic and still healthy, and updates roll out gradually.

!!! note "Definition: Readiness probe"

    A readiness probe is a regular check, for example `GET /ready`. While it fails, the Service sends no traffic to that Pod.

| Situation | Kubernetes reacts |
|---|---|
| a Pod's container crashes | restarts it |
| readiness probe fails | removes the Pod from the Service, no restart |
| a Node disappears | creates replacement Pods elsewhere |
| new image version | replaces Pods step by step (rollout); can roll back |

*What does each failure trigger?* Restart, traffic removal, replacement or a gradual update.

??? question "Quick check: A Pod runs but its database connection is down. What should the readiness probe do?"

    Fail, so the Service stops sending requests to that Pod until it works again.

## Putting it together

```mermaid
sequenceDiagram
    participant Y as You
    participant K as Kubernetes
    participant P as Pods
    participant B as Billing Service
    Y->>K: 1. apply Deployment + Service
    K->>P: 2. start 3 Pods on Nodes
    B->>K: 3. call order-service
    K->>P: 4. forward to a ready Pod
```

*How do the parts work together?* You declare, Kubernetes creates and routes, callers use the stable name.

**You can now:**

- explain what Kubernetes automates and when it is not worth it
- tell Node, Pod and container apart
- explain desired state and reconciliation
- read a minimal Deployment and Service manifest
- name what Kubernetes does on typical failures

## Check your understanding

??? question "1. Predict: one of three Pods is deleted. What does the Deployment do?"

    Its controller sees 2 instead of 3 and creates a new Pod.

??? question "2. Spot the mistake: 'Billing Service calls the Order Service Pod at 10.1.4.7.'"

    Pod addresses change when Pods are replaced. Call the Service name instead.

??? question "3. Choose: a static website, one small API, 25 independent services. Which need Kubernetes?"

    The website needs static hosting, the API a VM or a managed container service. Kubernetes can pay off for the 25 services, if the team can operate it.

??? question "4. Why can Kubernetes not guarantee availability by itself?"

    It needs enough Nodes in separate failure zones, and the application and its data services must support several copies.

??? question "5. Transfer: you want 2 Pods at night and 6 by day. Which field changes?"

    The `replicas` field, by hand or through an autoscaler that sets it.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): what happens inside the cluster after `kubectl apply`.
- Optional short units: [one server](units/01-one-server.md) · [many instances](units/02-many-instances.md) · [containers](units/03-containers.md) · [Pods](units/04-cluster-pods.md) · [desired state](units/05-desired-state.md) · [platform choice](units/06-choose-platform.md)

## Sources

Checked 2026-12-12. Official Kubernetes documentation; the manifests use stable APIs (`v1`, `apps/v1`) and were not applied to a cluster in this session.

- [Kubernetes: overview](https://kubernetes.io/docs/concepts/overview/)
- [Kubernetes: Pods](https://kubernetes.io/docs/concepts/workloads/pods/)
- [Kubernetes: Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Kubernetes: Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Kubernetes: probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
