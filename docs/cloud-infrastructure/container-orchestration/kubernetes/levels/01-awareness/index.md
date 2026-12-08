# Kubernetes – Level 1: How Kubernetes works

Kubernetes runs and manages applications. It can run several copies of an application on one or more computers.

For example, you can tell Kubernetes to run three copies of your Order Service. Kubernetes tries to keep three copies available. If one copy disappears, Kubernetes can create a replacement.

You can read this chapter without installing software. You need only basic knowledge of software development.

## 1. Why do we need Kubernetes?

Imagine that you run a Python Order Service on one Linux server. A client sends an HTTP request to the service on port 8000.

```mermaid
flowchart LR
    Client -->|HTTP request| A[Server A: Order Service]
    A -->|HTTP response| Client
```

The service returns the details of an order. This setup is simple. But if Server A fails, the service is not available.

You can run three copies of the same application on three servers.

!!! note "Definition: Instance and replica"

    An instance is one running copy of an application. A replica is a copy that performs the same role as another copy.

    **Example:** Three Order Service processes run on three computers.

!!! note "Definition: Load balancer"

    A load balancer distributes network connections or requests to available application instances.

    **Example:** It sends a request to one of three Order Service instances.

```mermaid
flowchart TD
    Client --> LB[Load balancer]
    LB --> A[Order Service A]
    LB --> B[Order Service B]
    LB --> C[Order Service C]
```

The client uses one address. The load balancer selects a destination.

Assume that each instance can handle 100 requests per second. Three instances can handle 300 requests per second under ideal conditions. If one instance fails, the other two can handle 200. This is a simple example, not a real measurement.

Now someone must start the instances. Someone must also find free resources, replace failed instances and update the application.

!!! note "Definition: Orchestration"

    Orchestration is the automatic coordination of applications and their resources.

    **Example:** A system starts three instances and replaces a missing instance.

Kubernetes provides orchestration. It does not repair errors in your application code.

## 2. How does Kubernetes get my application?

Each computer needs the same application code and libraries. It also needs a compatible runtime environment. Instead of installing Python and all libraries on each computer, you can build a container image.

!!! note "Definition: Container image"

    A container image contains the files and start information that an application needs.

    **Example:** An image contains Python, the application code and the required libraries.

!!! note "Definition: Registry"

    A registry stores container images. Computers can download images from it.

!!! note "Definition: Container and container runtime"

    A container provides an isolated environment for application processes. A container runtime creates and starts containers.

    **Example:** containerd is a container runtime.

```mermaid
flowchart LR
    Code[Python code] -->|Build| Image
    Image -->|Upload| Registry
    Registry -->|Download| Runtime
    Runtime -->|Start| Container
```

First, a build tool creates an image. Then the build system uploads the image to a registry. A container runtime can download the image and start a container.

Docker can build images and run containers. Kubernetes coordinates the execution of applications. Kubernetes does not build the image for you. It does not require Docker Engine as its container runtime.

## 3. Where does my application run?

!!! note "Definition: Cluster"

    A Kubernetes cluster is a group of computers and the components that manage them.

!!! note "Definition: Node"

    A Node is a computer in a cluster. It provides resources such as memory and CPU time.

    A Node can be a physical computer or a virtual machine.

!!! note "Definition: Control plane"

    The control plane contains the components that manage the cluster. Worker Nodes usually run the applications.

    In a small test cluster, both roles can share one computer.

Kubernetes needs a unit that it can assign to a Node. This unit is a Pod.

!!! note "Definition: Pod"

    A Pod is a unit that Kubernetes assigns to one Node. It contains one or more closely related containers.

    **Example:** One Pod contains one Order Service container.

    **Remember:** A Pod is not a Node or a container image.

```mermaid
flowchart TD
    CP[Control plane]
    subgraph A[Node A]
      P1[Pod 1: Order container]
      P2[Pod 2: Order container]
    end
    subgraph B[Node B]
      P3[Pod 3: Order container]
    end
    CP -. manages .-> A
    CP -. manages .-> B
```

The boxes show two Nodes. Node A runs two Pods. Node B runs one Pod. Each Pod contains one container. The dotted lines show management, not application traffic.

Containers in the same Pod share a network environment. They can communicate through localhost. Kubernetes places all containers of one Pod on the same Node.

A replacement Pod has a new identity. It can also have a different IP address. Data that exists only in application memory can be lost when the Pod stops.

??? question "Check: One Pod has an extra helper container. How many Pods and containers are there?"

    Three Pods and four containers. Kubernetes does not need a separate Pod for a helper that must run with the application.

## 4. How does Kubernetes know what to run?

You want three Order Service instances. You can describe this requirement instead of writing a script that starts each instance.

!!! note "Definition: Desired state"

    The desired state describes what you want the system to do.

    **Example:** Run three copies of the Order Service.

!!! note "Definition: Current state"

    The current state describes what the system observes at a given time.

    **Example:** Only two Pods exist.

!!! note "Definition: Controller"

    A controller monitors the system and requests changes to reach a desired state.

!!! note "Definition: Reconciliation"

    Reconciliation is the repeated process of checking the current state against the desired state.

    **Example:** The desired state is three Pods. The controller finds two Pods. It requests one more Pod.

```mermaid
flowchart TD
    S[Desired state: 3 Pods] --> C[Controller]
    I[Current state: 2 Pods] --> C
    C -->|Request replacement| P[New Pod]
    P -->|Observe again| C
```

A controller does not start the Python process itself. It changes cluster objects. Other components assign the new Pod to a Node and start the container.

!!! note "Definition: Deployment"

    A Deployment describes the desired version and number of Pods for an application. It also manages updates.

    **Example:** Run three Pods with image order-service:v1.

!!! note "Definition: ReplicaSet"

    A ReplicaSet maintains the desired number of matching Pods. A Deployment usually manages one or more ReplicaSets.

```mermaid
flowchart TD
    D[Deployment: version v1] --> R[ReplicaSet: 3 Pods]
    R --> P1[Pod 1]
    R --> P2[Pod 2]
    R --> P3[Pod 3]
```

The arrows show management relationships. The Deployment manages the ReplicaSet. The ReplicaSet controller maintains the number of Pods.

If a Pod disappears, the desired number stays at three. The controller can create a replacement Pod. If no suitable Node has free resources, the Pod cannot start.


<div class="academy-widget" data-academy-widget="reconciliation">
  <h3>Try it: Reconciliation</h3>
  <p>Change the desired number of Pods. Simulate a missing Pod and then a replacement.</p>
  <p class="academy-fallback">Example: The desired count is 3. If 1 Pod disappears, the current count is 2. A controller can request a replacement.</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

## 5. How do I tell Kubernetes what I want?

Kubernetes has an API for management requests.

!!! note "Definition: Kubernetes API and API server"

    The Kubernetes API is the interface for management requests. The API server receives these requests and checks them.

    **Example:** A request creates a Deployment.

!!! note "Definition: kubectl"

    kubectl is a command-line tool that sends requests to the Kubernetes API.

    **Example:** `kubectl get pods` lists Pods in the selected namespace.

    **Remember:** kubectl does not run the containers.

!!! note "Definition: Manifest"

    A manifest is a file that describes one or more Kubernetes objects. It usually uses YAML, a text format for structured data.

Here is a complete example of a Deployment. It uses NGINX as a small test application instead of the future Python Order Service. You do not need to run the example yet.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-demo
spec:
  replicas: 3
  selector:
    matchLabels:
      app: order-demo
  template:
    metadata:
      labels:
        app: order-demo
    spec:
      containers:
        - name: web
          image: nginx:1.28.0-alpine
          ports:
            - containerPort: 80
```

| Field | Meaning |
|---|---|
| apiVersion | API group and version |
| kind | Object type |
| metadata.name | Object name |
| replicas | Desired number of Pods |
| selector | Rule to find matching Pods |
| template | Description of each new Pod |
| image | Container image to use |
| containerPort | Intended container port, not a public port |

!!! note "Definition: Label and selector"

    A label is a key and value on an object. A selector is a rule that matches labels.

    **Example:** The selector matches Pods with the label app: order-demo.

In a test cluster, you can save the manifest as deployment.yml. The following commands illustrate how to submit and inspect it. Use only a dedicated test cluster and namespace. Follow the optional practical course for safe setup.

```bash
kubectl apply -f deployment.yml
kubectl get deployment,replicaset,pods
```

The first command sends the configuration to Kubernetes. The second command reads the resulting objects. The API can accept a manifest before the Pods are ready.

```mermaid
flowchart LR
    File[Manifest] --> K[kubectl]
    K -->|Management request| API[API server]
    API -. desired state .-> D[Deployment object]
```

The diagram shows management requests. It does not show the path of a client request to the application.

## 6. How do other applications find my Pods?

Pods have IP addresses. A replacement Pod can have a different address. Clients need a stable way to find the application.

!!! note "Definition: Kubernetes Service"

    A Service provides a stable network entry point for a group of matching Pods.

    **Example:** Other applications send requests to order-demo instead of using individual Pod IP addresses.

A common internal Service has a virtual IP address and a DNS name. DNS is the system that resolves names to addresses. The cluster network sends connections to suitable Pods.

```mermaid
flowchart TD
    Client -->|order-demo:80| S[Service]
    S --> P1[Pod 1: port 80]
    S --> P2[Pod 2: port 80]
    S --> P3[Pod 3: port 80]
```

The arrows show possible network paths. A request does not go to all three Pods at once.

Here is a Service for the example Deployment:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: order-demo
spec:
  selector:
    app: order-demo
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
```

The selector matches the labels of the Pods. The Service listens on port 80 and sends connections to port 80 of suitable Pods. ClusterIP means that the Service provides an internal network entry point.

The future Python Order Service can use port 8000 in its container. Its Service can still use port 80. In that case, targetPort is 8000.

A Service does not create Pods. A Deployment does not provide a stable network entry point. These objects solve different problems.

??? question "Check: All three Pods run, but the Service selector is wrong. Can clients reach them through this Service?"

    Not through that selector. The Service has no matching Pods in this example. Check the selector, labels and backend readiness.

## 7. What happens when something fails?

!!! note "Definition: Readiness probe"

    A readiness probe checks if a container can accept normal application traffic.

    A failed readiness probe normally removes the Pod from regular Service traffic.

!!! note "Definition: Liveness probe"

    A liveness probe checks if Kubernetes must restart a container.

    A failed readiness probe alone does not restart a container.

| Event | Kubernetes action | Limit |
|---|---|---|
| Container process stops | The kubelet can restart the container according to its restart policy. | A code error can cause repeated failures. |
| A managed Pod disappears | The ReplicaSet controller can request a new Pod. | Resources and the image must be available. |
| The image version changes | The Deployment can replace old Pods with new Pods. | The new version can contain errors. |

The kubelet is the agent on a Node that manages the execution of its assigned Pods. You will learn more about it in Level 2.

!!! note "Definition: Rollout and rollback"

    A rollout introduces a new version of an application. A rollback restores an earlier Deployment revision.

    **Remember:** A rollback does not automatically undo database changes.

Kubernetes helps with recovery. It does not guarantee that the application is always available. Three Pods on one Node can all fail if that Node fails. You also need sufficient resources, correct application behavior and a safe data strategy.

## 8. When should I use Kubernetes?

Use Kubernetes when its shared management functions justify the effort of operating a cluster. For one small internal application, a virtual machine or a managed container service can be simpler. A static website usually needs only static hosting.

Kubernetes is not a cloud provider or a build system. A CI/CD pipeline can build, test and deliver images. Kubernetes manages the execution of the applications.

## 9. Put the concepts together

```mermaid
flowchart TD
    Code -->|Build| Image
    Image -->|Runtime uses image| Pods[Pods on Nodes]
    K[kubectl] --> API[API server]
    API -. desired state .-> D[Deployment]
    D -. manages .-> R[ReplicaSet]
    R -. maintains .-> Pods
    Client --> Service
    Service --> Pods
```

The left and middle paths show how the application gets to the cluster. The client path shows how users reach the application. Management traffic and application traffic are different.

## 10. Check your understanding

Try to answer these questions in your own words before you open the answers.

1. What is the difference between a Node, a Pod and a container?
2. What is the difference between a Deployment and a Service?
3. What happens when one of three managed Pods disappears?
4. What does kubectl do?
5. Why do three Pods on one Node not guarantee availability?

??? question "Show the answers"

    1. A Node is a computer. A Pod is the unit that Kubernetes assigns to a Node. A container runs application processes.
    2. A Deployment describes the application version and desired Pods. A Service gives clients a stable network entry point.
    3. A controller can request a replacement Pod. Other components must place and start it.
    4. kubectl sends management requests to the Kubernetes API.
    5. All three Pods can become unavailable if the Node fails.

You can complete Level 1 when you can explain these concepts and choose a suitable use case for Kubernetes. Practical skill requires separate evidence.

## Optional practice and further reading

- [Start a test cluster and run an application](../../course/01-cluster.md)
- [Exercise](practice.md) · [Interview questions](interview.md) · [Quiz](quiz.md)
- [Level 2: Internal architecture](../02-understanding/index.md)
- Optional units: [processes](units/01-one-server.md), [instances](units/02-many-instances.md), [containers](units/03-containers.md), [Pods](units/04-cluster-pods.md), [desired state](units/05-desired-state.md), [platform choice](units/06-choose-platform.md).

## Sources

Official Kubernetes documentation: [Overview](https://kubernetes.io/docs/concepts/overview/), [Pods](https://kubernetes.io/docs/concepts/workloads/pods/), [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/), [kubectl](https://kubernetes.io/docs/reference/kubectl/), [Services](https://kubernetes.io/docs/concepts/services-networking/service/). Accessed 2026-12-08. Examples are illustrative. No cluster execution was performed for this revision.
