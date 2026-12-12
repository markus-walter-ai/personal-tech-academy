# Kubernetes: Trace

## What it is

Level 1 showed what Kubernetes does. This level traces how it does it. You follow one `kubectl apply` through the control plane until a container runs and receives traffic. Each step is done by a separate component that watches the API and acts on its own.

!!! tip "Key idea"

    Kubernetes is a set of independent loops around one API, not one program that runs your command.

## Overview

```mermaid
flowchart TD
    K[kubectl apply] --> A[API server + etcd]
    A --> C[Controllers create Pods]
    C --> S[Scheduler picks a Node]
    S --> L[kubelet starts containers]
    L --> E[Service routes traffic]
    class A authority
    class E ok
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which components act, in which order?* Each one reacts to a change in the API that the previous one made.

**Your path through this lesson** (45 minutes, no installation needed)

1. What happens when you run kubectl apply? (7 min)
2. Which controller creates the Pods? (8 min)
3. Who picks the Node? (8 min)
4. Who starts the container? (7 min)
5. How does traffic reach the Pods? (8 min)
6. When is a Pod ready for traffic? (7 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** the Order Service Deployment with 2 replicas, requesting 250m CPU and 128Mi memory per Pod.

## Step 1: What happens when you run kubectl apply?

!!! tip "Key idea"

    The API server checks the request and stores the object in etcd, and nothing runs yet.

!!! note "Definition: API server"

    The API server is the front door of the control plane. Every component reads and writes cluster state only through it.

!!! note "Definition: etcd"

    etcd is the key-value store in which the API server keeps all cluster objects.

```text title="Terminal: kubectl apply and its output"
$ kubectl apply -f order-service.yaml
deployment.apps/order-service created
```

```mermaid
sequenceDiagram
    participant K as kubectl
    participant A as API server
    participant E as etcd
    K->>A: 1. POST Deployment
    Note over A: authenticate, authorize, validate
    A->>E: 2. store object
    A-->>K: 3. created
```

*What does "created" mean?* The object is stored. Pods do not exist yet.

??? question "Quick check: kubectl reports created. Is the application running?"

    Not necessarily. Only the desired state was stored; controllers, scheduler and kubelet still have to act.

## Step 2: Which controller creates the Pods?

!!! tip "Key idea"

    The Deployment controller creates a ReplicaSet, and the ReplicaSet controller creates the Pod objects.

!!! note "Definition: ReplicaSet"

    A ReplicaSet keeps a fixed number of identical Pods. A Deployment creates one ReplicaSet per version.

!!! note "Definition: StatefulSet"

    A StatefulSet runs Pods with stable names (db-0, db-1) and their own storage claims, for databases and similar systems.

```text title="Terminal: Deployment, ReplicaSet and Pods after the apply"
$ kubectl get deploy,rs,pods
deployment.apps/order-service          2/2
replicaset.apps/order-service-7d9c5    2
pod/order-service-7d9c5-abcde          Running
pod/order-service-7d9c5-fghij          Running
```

| Workload | Use for |
|---|---|
| Deployment | stateless, replaceable copies |
| StatefulSet | stable identity and storage per Pod |
| DaemonSet | one Pod on every Node, for example a log agent |
| Job | work that runs to completion |

*Which object fits which workload?* Pick by identity, placement and lifetime.

??? question "Quick check: Does a StatefulSet replicate the database data?"

    No. It gives stable identities and storage. The database itself must replicate and back up its data.

## Step 3: Who picks the Node?

!!! tip "Key idea"

    The scheduler places each new Pod on a Node that has enough unreserved capacity for the Pod's requests.

!!! note "Definition: Scheduler"

    The scheduler watches Pods without a Node and assigns each one to a suitable Node. It does not start containers.

!!! note "Definition: Resource request"

    A resource request is the CPU and memory a container reserves. **Example:** `cpu: 250m` is a quarter of one CPU core.

```yaml title="YAML: resource requests of the Order Service container"
resources:
  requests: {cpu: 250m, memory: 128Mi}
```

| Node | Free CPU | Free memory | Fits? |
|---|---|---|---|
| A | 300m | 64Mi | no, too little memory |
| B | 700m | 512Mi | yes |

*Where can the Pod go?* Only to Node B. If no Node fits, the Pod stays `Pending`.

<div class="academy-widget" data-academy-widget="scheduler">
  <h3>Try it: Resource requests</h3>
  <p>Change the CPU and memory request. See which Nodes can fit the Pod.</p>
  <p class="academy-fallback">Example: 250m CPU and 128Mi memory fit Node B (700m, 512Mi). They do not fit Node A (300m, 64Mi).</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

??? question "Quick check: Which component selects a Node for a Pod?"

    The scheduler. It writes the Node name into the Pod; it does not start the container.

## Step 4: Who starts the container?

!!! tip "Key idea"

    The kubelet on the chosen Node starts the new Pod through the container runtime and reports its status.

!!! note "Definition: kubelet"

    The kubelet is the agent on every Node. It starts and watches the Pods assigned to its Node.

!!! note "Definition: Container runtime"

    The container runtime, for example containerd, pulls images and runs containers. The kubelet talks to it through the Container Runtime Interface (CRI).

```mermaid
sequenceDiagram
    participant A as API server
    participant L as kubelet (Node B)
    participant R as containerd
    L->>A: 1. watch: new Pod for Node B
    L->>R: 2. pull image, start container
    R-->>L: 3. running
    L->>A: 4. status: Running
```

*Who does the actual work on the machine?* The kubelet and the runtime; the control plane only records what should happen.

| Pod status | Usual cause |
|---|---|
| `Pending` | no Node fits, or the image is still loading |
| `ImagePullBackOff` | wrong image name or no registry access |
| `CrashLoopBackOff` | the container starts and exits again and again |

*What does each status point to?* Scheduling, image or application.

??? question "Quick check: A Pod shows ImagePullBackOff. Which component reports it?"

    The kubelet, because the runtime could not pull the image on that Node.

## Step 5: How does traffic reach the Pods?

!!! tip "Key idea"

    The Service keeps a list of ready Pod addresses, and each Node forwards Service traffic to one of them.

!!! note "Definition: EndpointSlice"

    An EndpointSlice lists the current addresses of the ready Pods behind a Service. Kubernetes updates it automatically.

!!! note "Definition: CNI plugin"

    A CNI (Container Network Interface) plugin gives each Pod an IP address and connects Pods across Nodes.

```text title="Terminal: EndpointSlice of the Order Service"
$ kubectl get endpointslices -l kubernetes.io/service-name=order-service
NAME                  ADDRESSTYPE   PORTS   ENDPOINTS
order-service-x7k2p   IPv4          8080    10.1.2.15,10.1.3.22
```

```mermaid
flowchart TD
    B[Billing Service] -->|order-service:80| S[Service]
    S --> P1[Pod 10.1.2.15]
    S --> P2[Pod 10.1.3.22]
    class B caller
    class S service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Where does a request go?* Cluster DNS resolves the Service name; the Node forwards to one listed Pod address.

??? question "Quick check: A Pod is replaced and gets a new IP address. Must Billing change anything?"

    No. The EndpointSlice is updated, and the Service name stays the same.

## Step 6: When is a Pod ready for traffic?

!!! tip "Key idea"

    Only Pods whose readiness probe succeeds are listed for the Service; a failing liveness probe restarts the container.

!!! note "Definition: Probe"

    A probe is a check the kubelet runs regularly, for example an HTTP request. Startup, readiness and liveness probes have different effects.

```yaml title="YAML: readiness and liveness probes"
readinessProbe: {httpGet: {path: /ready, port: 8080}, periodSeconds: 5}
livenessProbe:  {httpGet: {path: /healthz, port: 8080}, periodSeconds: 10}
```

| Probe fails | Effect |
|---|---|
| startup | other probes wait; restart after the limit |
| readiness | Pod removed from the Service, keeps running |
| liveness | container restarted |

*What does each failing probe do?* Readiness controls traffic; liveness controls restarts.

!!! warning "Do not check dependencies in liveness"

    If liveness fails when the database is down, all Pods restart at once and make the outage worse.

??? question "Quick check: A Pod is Running but not Ready. What does this mean?"

    The container runs, but its readiness probe fails, so the Service sends it no traffic.

## Putting it together

```mermaid
sequenceDiagram
    participant K as kubectl
    participant A as API server
    participant C as Controllers + scheduler
    participant L as kubelet
    K->>A: 1. apply Deployment
    C->>A: 2. create ReplicaSet and Pods, assign Node
    L->>A: 3. start containers, report Running, Ready
    Note over A: EndpointSlice lists ready Pods
```

*What happens after kubectl apply?* Independent components each make one change in the API until traffic can flow.

**You can now:**

- trace `kubectl apply` through API server, etcd, controllers, scheduler and kubelet
- choose between Deployment, StatefulSet, DaemonSet and Job
- explain resource requests and Pending Pods
- explain how a Service finds ready Pods
- tell readiness from liveness

## Check your understanding

??? question "1. What happens after kubectl apply, step by step?"

    The API server validates and stores the object. Controllers create a ReplicaSet and Pods. The scheduler assigns Nodes. The kubelet starts the containers and reports status.

??? question "2. Predict: every Node has only 100m free CPU, the Pod requests 250m. What happens?"

    The Pod stays Pending until capacity is free or a Node is added.

??? question "3. Spot the mistake: the liveness probe calls the database."

    A database outage would restart all Pods at once. Check dependencies in readiness, not liveness.

??? question "4. How does a StatefulSet differ from a Deployment?"

    It gives each Pod a stable name and its own storage claim. A Deployment runs interchangeable Pods. Data replication stays the database's job.

??? question "5. Transfer: you add a log agent that must run once on every Node. Which object?"

    A DaemonSet.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level, architect path: [Decide](../03-decide/index.md). Hands-on path: [Build](../04-build/index.md).
- Optional short units: [API object](units/01-api-object.md) · [API server and etcd](units/02-api-server-etcd.md) · [controller](units/03-controller.md) · [scheduler](units/04-scheduler.md) · [kubelet](units/05-kubelet.md) · [workload types](units/06-workload-types.md) · [Service networking](units/07-service-networking.md) · [probes](units/08-probes.md) · [complete flow](units/09-complete-flow.md)

## Sources

Checked 2026-12-12. Official Kubernetes documentation; command outputs are shortened illustrations and were not produced on a live cluster in this session.

- [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/)
- [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/) and [resource management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Container runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/) and [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
