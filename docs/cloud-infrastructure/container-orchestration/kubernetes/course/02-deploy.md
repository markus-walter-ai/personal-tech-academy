# 2. Run your first application

**Time:** 20 minutes · **Unit ID:** kubernetes-starter-02

[Previous: Connect to a cluster](01-cluster.md) · [Course home](../index.md)

Use the verified learning context and the shell function k from Lesson 1. You will run NGINX as a small example application. It stands in for the future Order Service.

## Step 1 – Create a Deployment

!!! note "Definition: Deployment"

    A Deployment describes the desired version and number of application Pods.

!!! note "Definition: Image"

    An image contains application files and the information needed to start the application.

```bash title="Terminal: check the cluster and namespace"
k get nodes
k get namespace academy-intro
k -n academy-intro create deployment order-demo --image=nginx:1.28.0-alpine
```

The option -n selects the learning namespace. The name order-demo is your choice. The --image option selects an existing image. Kubernetes does not build it. The version tag is illustrative, not a production security recommendation.

If the Deployment already exists from your earlier attempt, inspect it instead of creating it again.

## Step 2 – Inspect the result

!!! note "Definition: Pod"

    A Pod is a unit that Kubernetes assigns to one Node. It contains one or more related containers.

```bash title="Terminal: wait for the Deployment and list it"
k -n academy-intro rollout status deployment/order-demo --timeout=120s
k -n academy-intro get deployments
k -n academy-intro get pods -o wide
```

Sample output, with illustrative names and addresses:

```text title="Sample output of k get deployments"
NAME         READY   UP-TO-DATE   AVAILABLE
order-demo   1/1     1            1

NAME                     READY   STATUS    RESTARTS   NODE
order-demo-abc-x2abc     1/1     Running   0          academy-k8s
```

The Deployment has one ready replica. The Pod contains one ready container. The NODE column shows its assigned computer.

```mermaid
flowchart TD
    D[Deployment: 1 replica] -. manages indirectly .-> P
    subgraph N[Node]
      P[Pod with NGINX container]
    end
```

The dotted arrow shows management. The Deployment is not the container.

If the rollout fails, inspect the events:

```bash title="Terminal: inspect Pod events after a failed rollout"
k -n academy-intro describe pods -l app=order-demo
```

ImagePullBackOff can indicate an image download problem. Pending can indicate a scheduling or startup problem. Read the actual events before you change the configuration.

## Step 3 – Request the web page

!!! note "Definition: Port forwarding"

    Port forwarding creates a temporary connection from a local port to a port of a selected Pod.

In terminal A, run:

```bash title="Terminal A: forward a local port to the Deployment"
k -n academy-intro port-forward --address 127.0.0.1 deployment/order-demo 8080:80
```

Sample output: Forwarding from 127.0.0.1:8080 -> 80.

Keep terminal A open. In a second terminal on the same host, run:

```bash title="Terminal B: send an HTTP request to the forwarded port"
curl -i http://127.0.0.1:8080/
```

Expect HTTP 200 and a page with the text Welcome to nginx!. On a remote playground, use curl in the playground, not on your laptop. If port 8080 is in use, select another local port in both commands.

```mermaid
flowchart LR
    C[curl on port 8080] --> F[Port forward]
    F -->|Port 80| P[NGINX Pod]
```

The forward selects a Pod through the Kubernetes access path. It is not a normal Service network path or a production load balancer. The forward can stop when the selected Pod disappears.

Stop the forward with Ctrl+C. The application remains running.

??? question "Does stopping port forwarding stop the Deployment?"

    No. It only closes the temporary connection. The Deployment continues to manage its Pods.

**Success:** You have observed a running Pod and received an HTTP response. Keep the cluster and Deployment for the next lesson.

**[Next: Scale and observe recovery](03-explore.md)**

## Sources

[Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/), [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) and [Port forwarding](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/), accessed 2026-12-08. Output is illustrative. This lesson was not executed in this revision.
