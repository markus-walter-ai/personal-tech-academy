# Level 2 – Understand the Kubernetes architecture

When you ask Kubernetes to run three copies of an application, several programs cooperate. One stores your request. Another creates Pod objects. Another selects a computer. A program on that computer starts the containers.

This chapter follows one request from a YAML file to a working application. You do not need a cluster to read it. You should know what an image, Pod, Deployment and Service are. We use the fictional Order Service from Level 1. Its Python API listens on port 8000.

## 1. What happens when you use kubectl?

Assume that you already have an image named `order-service:v1`. You want three Pods to run it. You describe that requirement in a file.

!!! note "Definition: API object"

    An API object is a record that describes a resource in Kubernetes.

    **Example:** A Deployment object describes the application and its desired number of Pods.

!!! note "Definition: Manifest"

    A manifest is a file that describes API objects. It usually uses YAML, a text format for structured data.

!!! note "Definition: kubectl"

    kubectl is a command-line client. It sends requests to the Kubernetes API.


```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-service
spec:
  replicas: 3
```

This is an excerpt, not a complete manifest. A complete Deployment also needs a Pod template and a selector.

| Field | What it describes |
|---|---|
| apiVersion | The API group and version |
| kind | The object type |
| metadata | The object's identity and descriptive information |
| spec | The desired state |
| status | The observed state, when the object type has this field |

The file does not run anything. A command such as `kubectl apply -f deployment.yml` sends the object to the cluster. A change in Git alone does not change Kubernetes. A tool must submit that change.

!!! note "Definition: Namespace"

    A namespace is a name scope for many Kubernetes objects.

    **Example:** Two namespaces can each contain a Deployment named order-service. Nodes are not namespaced.


A namespace is not a separate computer. It is also not a complete security boundary.

??? question "The YAML file says replicas: 3. Does that mean three Pods run?"

    No. The file describes a requirement. Kubernetes must accept the request and perform the necessary work.

## 2. Where does Kubernetes store its state?

!!! note "Definition: API server"

    The API server receives management requests. It provides the Kubernetes API.

!!! note "Definition: etcd"

    etcd is a distributed key-value database. Kubernetes uses it to store its API data.


The API server checks the request before it stores the object. Authentication checks the identity of the caller. Authorization checks what the caller can do. Admission checks additional rules for the request. Validation checks the object against the API's requirements.

```mermaid
flowchart LR
    K[kubectl] -->|Management request| A[API server]
    A <-->|Store and read API data| E[(etcd)]
```

The arrow from kubectl shows a management request. The arrows between the API server and etcd show access to the stored data.

etcd does not store orders from the Order Service. It stores cluster data, such as the desired replica count. The application must store its own data separately.

A successful API response means that the API operation succeeded. It does not mean that the application is ready. The remaining work takes place independently.

## 3. How does Kubernetes create Pods?

!!! note "Definition: Controller"

    A controller observes API objects and requests changes to reach a desired state.

!!! note "Definition: Reconciliation"

    Reconciliation is the repeated process of checking the current state against the desired state. The controller acts on a difference.

!!! note "Definition: ReplicaSet"

    A ReplicaSet maintains the desired number of matching Pods. A Deployment manages ReplicaSets for its application versions.


The Deployment controller sees the new Deployment. It creates or updates a ReplicaSet with the required Pod template. The ReplicaSet controller then creates missing Pod objects.

```mermaid
flowchart TD
    D[Deployment: 3 replicas of v1] -->|Deployment controller| R[ReplicaSet: 3 Pods]
    R -->|ReplicaSet controller| P1[Pod A]
    R --> P2[Pod B]
    R --> P3[Pod C]
```

The arrows show ownership and management. They do not show running processes. At this point, a Pod object can exist without a container.

Controllers use API lists and watches. A watch lets a program receive information about object changes. Each controller can repeat its work after an error. It does not depend on one uninterrupted chain of shell commands.

If one Pod disappears, the desired replica count does not change. The ReplicaSet controller can create a replacement. If you change the Pod template to a new image, the Deployment controller manages the replacement of the old version.

??? question "Which controller creates the missing Pod object?"

    The ReplicaSet controller. The Deployment controller manages the ReplicaSet. Neither controller directly starts the container.

## 4. Who chooses the computer?

!!! note "Definition: Scheduler"

    The scheduler selects a suitable Node for a Pod that has no assigned Node.

!!! note "Definition: Resource request"

    A resource request describes the CPU or memory that a container needs. The scheduler uses requests to decide where a Pod fits.


CPU is measured in CPU units. The suffix m means one thousandth of a CPU unit. For example, 250m means 0.25 CPU. Mi means mebibytes of memory. One Mi is 1,048,576 bytes.

Suppose that one Pod requests 250m CPU and 128Mi memory. Two Nodes have these remaining resources for requests:

| Node | CPU | Memory | Result |
|---|---:|---:|---|
| A | 300m | 64Mi | Not enough memory |
| B | 700m | 512Mi | Fits |

The scheduler first filters out unsuitable Nodes. It then scores the remaining Nodes and selects one. This is a simplified example. Real scheduling also considers placement rules and other constraints.

```mermaid
flowchart LR
    P[Unassigned Pod] --> S[Scheduler]
    S -. Does not fit .-> A[Node A]
    S -->|Bind Pod| B[Node B]
```

Binding records the choice in the API. It does not start a process. The scheduler also does not create new computers by itself.

!!! note "Definition: Pending"

    Pending is a Pod phase. It includes Pods that Kubernetes has not yet started, for example because a Node is unavailable or an image is still downloading.


Look at the Pod events to find the reason. Do not assume that Pending always means a scheduling failure.


<div class="academy-widget" data-academy-widget="scheduler">
  <h3>Try it: Resource requests</h3>
  <p>Change the CPU and memory request. See which Nodes can fit the Pod.</p>
  <p class="academy-fallback">Example: A request of 250m CPU and 128Mi memory fits Node B (700m and 512Mi) but not Node A (300m and 64Mi).</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

## 5. Who starts the container?

!!! note "Definition: kubelet"

    The kubelet is an agent on a Node. It manages the execution of the Pods assigned to that Node.

!!! note "Definition: Container Runtime Interface (CRI)"

    CRI is the interface that the kubelet uses to communicate with a compatible container runtime.

    **Example:** containerd and CRI-O can provide this interface.


The kubelet observes the Pod assignment through the API. It asks the runtime to prepare the container and start the application. The runtime downloads the image if necessary. Network and storage components also prepare the required resources.

```mermaid
sequenceDiagram
    participant A as API server
    participant K as kubelet on Node B
    participant R as Container runtime
    participant I as Registry
    K->>A: Observe assigned Pods
    K->>R: Prepare container
    R->>I: Download image if necessary
    R->>R: Start application process
    R-->>K: Report runtime state
    K->>A: Update Pod status
```

The diagram shows a simplified start. The kubelet reports status to the API. The scheduler does not manage the running process.

If the process fails, the kubelet can restart its container according to the restart policy. The same Pod can remain. If the Pod itself disappears, a controller can create a different Pod object.

## 6. Which workload object should I use?

!!! note "Definition: Workload"

    A workload is an application or a task that runs in the cluster.


The Order Service is a long-running API. A data import is different. It should stop after it completes. Kubernetes provides several workload objects to express these different requirements.

| Object | Purpose | Order system example |
|---|---|---|
| Deployment | Manage replaceable Pods | Order API |
| StatefulSet | Manage Pods with stable identities | A database member |
| Job | Run a task to completion | Import a set of orders |
| CronJob | Create Jobs on a schedule | Daily report |
| DaemonSet | Run a Pod on each eligible Node | Node log collector |

!!! note "Definition: StatefulSet"

    A StatefulSet manages Pods that require stable identities and ordered operations. It can provide each replica with its own storage claim.

!!! note "Definition: PersistentVolume (PV)"

    A PersistentVolume is an API object that represents storage available to the cluster.

!!! note "Definition: PersistentVolumeClaim (PVC)"

    A PersistentVolumeClaim requests storage for a workload. Kubernetes can bind the claim to suitable storage.


A database may need stable storage. A StatefulSet does not implement database replication. It does not make backups. The database and its operators must handle these functions. An external managed database can also be a good choice.

## 7. How do clients reach the application?

Our three Order Pods now have network addresses. A replacement Pod can get a different address. The client should not need to discover every replacement.

!!! note "Definition: ClusterIP Service"

    A ClusterIP Service provides a stable virtual IP address inside the cluster. It identifies a group of network destinations.

!!! note "Definition: EndpointSlice"

    An EndpointSlice contains endpoint addresses, ports and conditions for a Service.

    **Example:** A slice can record the IP addresses of the ready Order Pods.

!!! note "Definition: Container Network Interface (CNI)"

    CNI is an interface for configuring container networking. A compatible network implementation connects Pods to the network.


A Service selects Pods through labels. For a Service with a selector, a controller updates EndpointSlices. The service network implementation uses the endpoint information to route connections. A component such as kube-proxy can implement this behavior. Other implementations are possible.

Example, with fictional addresses:

| Object | Address |
|---|---|
| Order Service | 10.96.5.20:80 |
| Pod A | 10.244.1.8:8000 |
| Pod B | 10.244.2.9:8000 |
| Pod C | 10.244.2.10:8000 |

The client asks DNS (Domain Name System) to resolve the name order-service. DNS returns the Service address in this example. The client connects to that address. The service network sends the connection to a suitable Pod.

```mermaid
flowchart TD
    C[Client Pod] -->|Name query| DNS[Cluster DNS]
    DNS -->|Service address| C
    C -->|HTTP port 80| S[Service network]
    S -->|Port 8000| A[Ready Pod A]
    S -->|Port 8000| B[Ready Pod B]
    E[EndpointSlices] -. Endpoint information .-> S
```

The solid arrows show communication. The dotted arrow shows configuration information. An EndpointSlice does not forward network packets. The API server and scheduler do not handle ordinary application requests.

A Service is not automatically a public web gateway. An external entry point needs suitable infrastructure, such as a LoadBalancer Service or an Ingress or Gateway implementation.

??? question "DNS returns the Service address, but the selector matches no Pods. Can the client use the application?"

    Not through the Service in this example. DNS works, but the Service has no matching backend. Check the labels, selector and endpoint conditions.

## 8. When is a Pod ready for traffic?

A process can start before it can answer requests. The Order Service may need 15 seconds to initialize. Sending traffic too early can cause errors.

!!! note "Definition: Probe"

    A probe is a health check that the kubelet performs on a container.

!!! note "Definition: Startup probe"

    A startup probe checks whether startup has completed. It delays readiness and liveness checks until it succeeds.

!!! note "Definition: Readiness probe"

    A readiness probe checks whether a container can accept normal traffic. A failure normally removes the Pod from regular Service traffic.

!!! note "Definition: Liveness probe"

    A liveness probe checks whether a container needs a restart. Repeated failures can cause the kubelet to restart the container according to its restart policy.


```mermaid
flowchart TD
    Start[Process starts] --> SP{Startup probe if configured}
    SP -->|Success| R[Readiness checks]
    SP -->|Success| L[Liveness checks]
    R -->|Ready| Traffic[Normal Service traffic]
    R -->|Not ready| Wait[Keep checking]
    L -->|Failure threshold| Restart[Restart container]
```

These checks have different purposes. A temporary database failure should not automatically restart every Order container. A restart can make the incident worse.

Running is a Pod phase. Ready is a condition. A Pod can be Running and not Ready. A ready Pod can still have an application bug. Verify the actual HTTP result as well.

## 9. Trace the full process

```mermaid
sequenceDiagram
    participant U as kubectl
    participant A as API server
    participant E as etcd
    participant C as Controllers
    participant S as Scheduler
    participant K as kubelet
    participant R as Runtime
    U->>A: Apply Deployment
    A->>E: Store API object
    A-->>U: Confirm API operation
    C->>A: Create ReplicaSet and Pod objects
    S->>A: Bind Pod to Node
    K->>A: Observe assigned Pod
    K->>R: Start container
    R-->>K: Report container state
    K->>A: Report status and readiness
    C->>A: Update Service endpoint information
```

This is a teaching sequence. The actual components use independent, asynchronous loops. They can repeat steps and act at different times.

The application path is separate: client → DNS lookup → Service network → ready Pod → response. If the API accepts a Deployment, you still need to check its Pods and test the application.

| Observation | First question |
|---|---|
| API rejects the manifest | Is the object valid and permitted? |
| Pod stays Pending | What do the scheduling or startup events say? |
| ImagePullBackOff | Can the runtime obtain the image? |
| Running, not Ready | Which readiness check fails? |
| Service has no ready endpoints | Do the labels match? Are the Pods ready? |

## 10. Check your understanding

Draw two diagrams: the management path and the application path. Name the component that stores state, creates Pods, selects Nodes and starts containers. Explain why a StatefulSet does not make a database highly available.

??? question "Show the answers"

    The API server stores API data in etcd. Controllers create and update objects. The scheduler chooses a Node. The kubelet and runtime start containers. DNS and the Service network help clients reach ready Pods. A StatefulSet gives stable identities and can provide storage claims. Database replication and recovery remain separate tasks.

You complete this level when you can trace the two paths without the diagram and explain two failure cases. Practical evidence is required at Level 3.

## Optional practice

[Exercise](practice.md) · [Interview questions](interview.md) · [Quiz](quiz.md) · [Level 3](../03-implementation/index.md)

Additional units: [API objects](units/01-api-object.md), [API server and etcd](units/02-api-server-etcd.md), [controllers](units/03-controller.md), [scheduler](units/04-scheduler.md), [kubelet](units/05-kubelet.md), [workloads](units/06-workload-types.md), [networking](units/07-service-networking.md), [probes](units/08-probes.md), [full flow](units/09-complete-flow.md).

## Sources

Primary references, accessed 2026-12-08. Examples are original teaching models. They use stable Kubernetes APIs. Check your cluster version before execution.

- [Components](https://kubernetes.io/docs/concepts/overview/components/)
- [Objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Resources](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
