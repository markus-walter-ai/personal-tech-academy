# Kubernetes: Build

## What you will build

You deploy a small web application to your own learning cluster and test it like a real service. You write the Deployment and Service, send a real HTTP request through the Service and scale the application. Then you break an update on purpose and roll it back. Every step has a command, the expected output and the cleanup.

!!! tip "Key idea"

    You change a manifest, Kubernetes moves the cluster to it, and you check the result with a real request.

## Overview

```mermaid
flowchart TD
    S1[1. Safe environment] --> S2[2. Manifest]
    S2 --> S3[3. Deploy and test]
    S3 --> S4[4. Scale and recover]
    S4 --> S5[5. Failed update]
    S5 --> S6[6. Configuration]
```

*How do the steps build on each other?* All steps use the same Deployment, `academy-web`, in the namespace `academy-intro`.

- **Safe environment:** you confirm that every command reaches your learning cluster only.
- **Manifest:** a file that declares two web server Pods and a Service.
- **Deploy and test:** you apply the file and send an HTTP request through the Service.
- **Scale and recover:** you change the Pod count and delete a Pod.
- **Failed update:** you deploy a broken image and roll back.
- **Configuration:** you see how a Secret stores its value.

**Your path through this lesson** (60 minutes, with a learning cluster)

1. Is your environment safe? (8 min)
2. What does the manifest declare? (12 min)
3. Do the Pods start and does the Service answer? (12 min)
4. What happens when you scale or lose a Pod? (8 min)
5. How do you recover from a failed update? (12 min)
6. How do you add configuration safely? (8 min)

You need [Level 2](../02-trace/index.md) and a learning cluster from the [cluster setup lesson](../../course/01-cluster.md). That lesson defines a shell function `k`, which runs `kubectl` with your learning context only. **Lab used in this lesson:** an NGINX web server named `academy-web`. It stands in for the Order Service, because it needs no build step.

## Step 1: Is your environment safe?

!!! tip "Key idea"

    Check the cluster and namespace before every lab, so that no command can reach a production cluster.

`kubectl` can hold access to several clusters at once. The active context decides which one receives your commands.

!!! note "Definition: Context"

    A kubectl context names a cluster, a user and usually a namespace. **Example:** `minikube`.

!!! note "Definition: Namespace"

    A namespace is a named group of objects inside one cluster. **Example:** `academy-intro` holds all objects of this lab.

```text title="Terminal: check the learning cluster and namespace"
$ k get nodes
NAME       STATUS   ROLES           AGE   VERSION
minikube   Ready    control-plane   12m   v1.34.0
$ k get namespace academy-intro
NAME            STATUS   AGE
academy-intro   Active   10m
```

| Check | Expected | If not |
|---|---|---|
| Node name | your learning cluster | stop and fix the context |
| Namespace | `academy-intro`, Active | create it as in the setup lesson |

*When is it safe to continue?* Only when both rows match. Names and versions on your machine can differ.

!!! warning "Never run this lab in a shared or production context"

    The lab deletes Pods on purpose. Use a cluster that only you use.

??? question "Quick check: `k get nodes` shows ten Nodes named `prod-eu-…`. What do you do?"

    Stop. You are connected to the wrong cluster. Switch to your learning context before any other command.

## Step 2: What does the manifest declare?

!!! tip "Key idea"

    The manifest declares the result, and labels connect the Deployment, its Pods and the Service.

Download [web.yml](lab/web.yml) into your working folder. It holds two objects: a Deployment and a Service. You do not list actions such as "start a Pod". You declare the result, and the controllers from Level 2 reach it.

!!! note "Definition: Declarative configuration"

    Declarative configuration describes the result you want, not the steps to get there. **Example:** `replicas: 2`.

!!! note "Definition: Resource limit"

    A resource limit is the most CPU or memory a container may use. Above its memory limit, the container is killed.

```yaml title="YAML: Deployment part of web.yml (excerpt)"
spec:
  replicas: 2
  selector:
    matchLabels: {app: academy-web}
  template:
    metadata:
      labels: {app: academy-web}
    spec:
      containers:
        - name: web
          image: nginx:1.28.0-alpine
          resources:
            requests: {cpu: 50m, memory: 32Mi}
            limits: {cpu: 200m, memory: 128Mi}
```

*Which lines matter most?* The label `app: academy-web` must match in the selector and in the Pod template. The full file adds the probes from Level 2 and a Service that selects Pods by the same label.

| Field | Used by | Effect |
|---|---|---|
| `requests` | scheduler | picks a Node with enough free capacity |
| `limits` | container runtime | slows down CPU use, kills on too much memory |
| `readinessProbe` | kubelet | adds the Pod to the Service only when ready |

The file also sets `automountServiceAccountToken: false`. The web server never calls the Kubernetes API, so it gets no API token.

??? question "Quick check: What is the difference between a request and a limit?"

    The scheduler uses the request to place the Pod. The limit caps use: too much CPU is slowed down, too much memory kills the container.

## Step 3: Do the Pods start and does the Service answer?

!!! tip "Key idea"

    A Deployment is working only when its Pods are ready and a real request through the Service returns the page.

First let the API server check the file without storing it (`--dry-run=server`). Then apply it and wait until the rollout is complete.

```text title="Terminal: dry run, apply and rollout status"
$ k apply --dry-run=server -f web.yml
deployment.apps/academy-web created (server dry run)
service/academy-web created (server dry run)
$ k apply -f web.yml
deployment.apps/academy-web created
service/academy-web created
$ k -n academy-intro rollout status deployment/academy-web --timeout=120s
deployment "academy-web" successfully rolled out
```

Now test from inside the cluster. A temporary client Pod calls the Service by its name.

```text title="Terminal: HTTP check from a temporary client Pod"
$ k -n academy-intro run http-check --image=nginx:1.28.0-alpine \
    --restart=Never --command -- sh -ec 'wget -qO- http://academy-web/ | grep -q nginx'
$ k -n academy-intro wait --for=jsonpath='{.status.phase}'=Succeeded pod/http-check --timeout=120s
pod/http-check condition met
$ k -n academy-intro delete pod http-check
```

| You see | First check |
|---|---|
| Pod `Pending` | events and resource requests: `k -n academy-intro describe pod POD_NAME` |
| `ImagePullBackOff` | image name and registry access |
| `Running`, not ready | readiness probe events |
| no endpoints | Service selector against Pod labels |

*What does each symptom point to?* Run `describe` before you change anything.

??? question "Quick check: The Deployment exists, but the client Pod fails. Name two likely causes."

    The Pods are not ready yet, or the Service selector does not match the Pod labels. Check readiness and `k -n academy-intro get endpointslices`.

## Step 4: What happens when you scale or lose a Pod?

!!! tip "Key idea"

    You change only the desired count, and the controller creates or replaces Pods until the count matches.

!!! note "Definition: Horizontal scaling"

    Horizontal scaling changes the number of Pod copies. **Example:** from 2 to 3 replicas.

```text title="Terminal: scale to 3 Pods, then delete one Pod"
$ k -n academy-intro scale deployment academy-web --replicas=3
$ k -n academy-intro get pods -l app=academy-web
NAME                           READY   STATUS
academy-web-6d4b8c7f9-2xkqp    1/1     Running
academy-web-6d4b8c7f9-8hj4m    1/1     Running
academy-web-6d4b8c7f9-tq7vn    1/1     Running
$ k -n academy-intro delete pod academy-web-6d4b8c7f9-2xkqp
$ k -n academy-intro get pods -l app=academy-web
academy-web-6d4b8c7f9-8hj4m    1/1     Running
academy-web-6d4b8c7f9-tq7vn    1/1     Running
academy-web-6d4b8c7f9-w5n2r    0/1     ContainerCreating
```

| Your action | Desired | Running before | Controller does |
|---|---|---|---|
| scale to 3 | 3 | 2 | creates 1 Pod |
| delete one Pod | 3 | 2 | creates 1 Pod (`w5n2r`) |

*What did the controller do?* Both times it compared desired with running and created one Pod. Your Pod names will differ.

!!! warning "The file still says 2"

    The next `k apply -f web.yml` sets the count back to 2. For a lasting change, edit the file.

??? question "Quick check: All three Pods run on one Node. Does that protect against a Node failure?"

    No. All copies fail together. Copies must be spread over several Nodes.

## Step 5: How do you recover from a failed update?

!!! tip "Key idea"

    A rolling update keeps old Pods until new ones are ready, so a broken image stops only the update.

!!! note "Definition: Rolling update"

    A rolling update replaces Pods in small batches. Old and new versions run side by side for a short time.

!!! note "Definition: Rollback"

    A rollback returns a Deployment to an earlier revision. It does not undo changes outside Kubernetes, such as a database migration.

Set the update rule: `maxSurge: 1` allows one extra Pod during the update. `maxUnavailable: 0` keeps all 3 old Pods until a new one is ready. Then deploy an image that does not exist.

```text title="Terminal: broken update and rollback"
$ k -n academy-intro patch deployment academy-web --type=merge \
    -p '{"spec":{"strategy":{"rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
$ k -n academy-intro set image deployment/academy-web web=nginx:does-not-exist
$ k -n academy-intro rollout status deployment/academy-web --timeout=60s
Waiting for deployment "academy-web" rollout to finish: 1 out of 3 new replicas have been updated...
error: timed out waiting for the condition
$ k -n academy-intro rollout undo deployment/academy-web
deployment.apps/academy-web rolled back
```

| Pod | Image | State during the failed update |
|---|---|---|
| 3 old Pods | `nginx:1.28.0-alpine` | Running, ready, serve traffic |
| 1 new Pod | `nginx:does-not-exist` | `ImagePullBackOff`, gets no traffic |

*Why does the service keep working?* The new Pod never became ready, so no old Pod was removed. After the rollback, repeat the HTTP check from step 3.

??? question "Quick check: What does `maxUnavailable: 0` guarantee during this update?"

    The controller removes no old Pod until a new Pod is ready. With a broken image, the old Pods keep serving.

## Step 6: How do you add configuration safely?

!!! tip "Key idea"

    A ConfigMap holds normal settings and a Secret holds sensitive values, but a Secret is only encoded, not encrypted.

!!! note "Definition: ConfigMap"

    A ConfigMap stores settings, such as a log level, that Pods read as files or environment variables.

!!! note "Definition: Secret"

    A Secret stores sensitive values, such as a password. Its access must be restricted with permissions.

Create a Secret as output only (`--dry-run=client`), so nothing reaches the cluster. Look at how it stores the value.

```text title="Terminal: the Secret value is only Base64-encoded"
$ k create secret generic db-login --from-literal=password=EXAMPLE_PASSWORD \
    --dry-run=client -o yaml | grep password
  password: RVhBTVBMRV9QQVNTV09SRA==
$ echo RVhBTVBMRV9QQVNTV09SRA== | base64 -d
EXAMPLE_PASSWORD
```

| Object | Holds | Safe in Git? |
|---|---|---|
| ConfigMap | log level, feature switches | yes |
| Secret | passwords, keys | no, Base64 is reversible |

*Where may each object live?* Anyone who reads the Secret file reads the password. Use a secret manager for real values.

??? question "Quick check: Why must you not commit a real Secret file to Git?"

    Base64 is an encoding that anyone can reverse with one command. The real password would be readable for everyone with access to the repository.

## Putting it together

```mermaid
sequenceDiagram
    participant You
    participant A as API server
    participant D as Deployment controller
    participant P as Pods
    You->>A: 1. apply web.yml
    D->>P: 2. create 2 ready Pods
    You->>P: 3. HTTP check through Service
    You->>A: 4. scale, break, roll back
    D->>P: 5. replace Pods to match
```

*What did you change, and who reacted?* You changed only the desired state. The controller changed the Pods each time.

Clean up only this lab's objects:

```text title="Terminal: clean up the lab objects"
$ k delete -f web.yml
deployment.apps "academy-web" deleted
service "academy-web" deleted
```

Stop or delete the learning cluster when you no longer need it. The [automated kind lab](../../lab/README.md) runs similar steps as a script.

**You can now:**

- deploy an application from a manifest and explain its labels, requests and limits
- prove with a real HTTP request that a Service reaches ready Pods
- scale a Deployment and watch it replace a lost Pod
- recover from a failed update with a rollback
- explain why a Secret file does not belong in Git

## Check your understanding

??? question "1. How does a Service find its Pods?"

    By its label selector. Kubernetes lists the matching, ready Pods in an EndpointSlice, and the Service sends traffic to those addresses.

??? question "2. Predict: you set `replicas: 3` with `k scale`, then run `k apply -f web.yml` with `replicas: 2`. How many Pods run?"

    Two. The apply sets the desired state back to the value in the file.

??? question "3. Spot the mistake: the selector says `app: web`, the Pod template label says `app: academy-web`."

    The labels do not match. The API server rejects a Deployment whose selector does not match its template. A Service with this selector would find no endpoints.

??? question "4. Which probe decides whether a Pod receives Service traffic?"

    The readiness probe. A failing liveness probe restarts the container instead.

??? question "5. Predict: `maxSurge: 1`, `maxUnavailable: 0`, 3 replicas, broken image. How many Pods serve traffic?"

    Three old Pods. The one new Pod never becomes ready, so no old Pod is removed.

??? question "6. Transfer: a new version changed the database schema. Does `rollout undo` restore the old schema?"

    No. A rollback restores only the Deployment revision. Plan schema changes that work with both versions.

??? question "7. A container with a 128Mi memory limit uses 200Mi. What happens?"

    The container is killed for using too much memory. Kubernetes then restarts it.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Operate](../05-operate/index.md): diagnose incidents, scale with measurements and protect the cluster.
- Optional: [automated kind lab](../../lab/README.md)

## Sources

Checked 2026-12-12. Official Kubernetes documentation. Command outputs are shortened illustrations; they were not produced on a live cluster in this session. Names, ages and versions on your cluster differ.

- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Resource management for Pods and containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/) and [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
