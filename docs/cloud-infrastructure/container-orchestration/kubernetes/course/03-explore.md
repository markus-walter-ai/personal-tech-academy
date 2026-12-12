# 3. Scale the application and observe recovery

**Time:** 25–30 minutes · **Unit ID:** kubernetes-starter-03

[Previous: Run an application](02-deploy.md) · [Course home](../index.md)

Use the learning context from Lesson 1 and the order-demo Deployment from Lesson 2. You will inspect its objects, increase the replica count and observe a replacement Pod.

## Step 1 – Inspect the objects

```bash title="Terminal: inspect the Deployment, ReplicaSet and Pod"
k -n academy-intro get deployment,replicaset,pod
k -n academy-intro describe deployment order-demo
k -n academy-intro logs deployment/order-demo --tail=20
```

Sample output:

```text title="Sample output of k get deployment,replicaset,pod"
deployment.apps/order-demo        1/1
replicaset.apps/order-demo-abc    1
pod/order-demo-abc-x2abc          1/1 Running
```

!!! note "Definition: ReplicaSet"

    A ReplicaSet maintains the desired number of matching Pods. A Deployment manages its ReplicaSets.

```mermaid
flowchart TD
    D[Deployment] --> R[ReplicaSet]
    R --> P[Pod]
```

The arrows show management. The Deployment manages the ReplicaSet. The ReplicaSet controller maintains the Pods.

The API server receives management requests. etcd stores API data. The scheduler selects a Node. The kubelet and container runtime start containers. See [Level 2](../levels/02-trace/index.md) for the full explanation.

## Step 2 – Change the desired state

!!! note "Definition: Reconciliation"

    Reconciliation is the repeated process of checking the current state against the desired state. A controller acts on a difference.

```bash title="Terminal: scale to three Pods"
k -n academy-intro scale deployment order-demo --replicas=3
k -n academy-intro rollout status deployment/order-demo --timeout=120s
k -n academy-intro get pods -o wide
```

Expect three ready Pods. The scale command changes the desired replica count. Controllers request two additional Pods.

```mermaid
flowchart LR
    D[Desired: 3] --> C[Controller]
    I[Current: 1] --> C
    C -->|Create 2 Pod objects| P[New Pods]
```

This shows the change in the required count. Other components assign and start the Pods.

## Step 3 – Observe a replacement

Select one of your three order-demo Pods. Replace POD_NAME with its actual name. Do this only in your own temporary cluster.

```bash title="Terminal: delete one Pod and watch the replacement"
k -n academy-intro delete pod POD_NAME
k -n academy-intro get pods -w
```

Observe the new Pod name. Stop the watch with Ctrl+C when three Pods are ready.

```mermaid
flowchart LR
    A[Desired 3, current 3] -->|Delete one Pod| B[Desired 3, current 2]
    B --> C[Replacement Pod requested]
    C --> D[Three ready Pods if successful]
```

The desired count remains three. A controller requests a replacement. A suitable Node and image must be available. The new Pod has its own identity.

Three Pods on one Node do not protect the application from a Node failure.

??? question "Who selects a Node and who starts the container?"

    The scheduler selects a suitable Node. The kubelet and its container runtime start the container on that Node.

## Step 4 – Continue or clean up

The next problem is stable network access. Follow [Level 4](../levels/04-build/index.md) to create a Service, test it from a client Pod and perform an update.

If you are finished with this starter application:

```bash title="Terminal: remove the starter application"
k -n academy-intro delete deployment order-demo
```

Keep the learning namespace if you want to continue with Level 4.

To pause your dedicated Minikube cluster, run minikube stop -p academy-k8s. To remove it completely, run minikube delete -p academy-k8s. Confirm that the profile belongs to this course. Do not delete other profiles.

**Success:** You can explain the three objects and have observed the replica count change and a Pod replacement.

## Sources

[Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/), [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/) and [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), accessed 2026-12-08. Actual lab execution remains to be verified.
