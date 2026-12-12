# 1. Connect to your first Kubernetes cluster

**Time:** 15–30 minutes, plus installation time if necessary · **Unit ID:** kubernetes-starter-01

[Course home](../index.md)

First, get access to a working Kubernetes cluster. Then you can start an application and observe its behavior.

!!! note "Definition: Cluster"

    A cluster is a group of computers and the components that manage them.

!!! note "Definition: Node"

    A Node is a computer in a cluster. It provides resources for applications.

## Step 1 – Choose a learning environment

**Without installation:** Open the [Kubernetes playground](https://killercoda.com/playgrounds/scenario/kubernetes). Use only a temporary learning cluster. Do not enter company credentials or customer data. Sessions are limited. Keep the same session for all three starter lessons. If it expires, start again.

**On your Linux computer:** Use Minikube. It creates a small Kubernetes environment for learning. Minikube needs a compatible container or virtual-machine driver.

If you use the browser playground, go to Step 3.

## Step 2 – Start Minikube

Check your existing tools:

```bash title="Terminal: check your existing tools"
uname -m
minikube version
docker version
```

If Minikube is missing, follow its [installation instructions](https://minikube.sigs.k8s.io/docs/start/). Select the correct architecture.

If Docker is not installed, use the installation instructions for your distribution. On a private Debian- or Ubuntu-based learning machine, the distribution's docker.io package is one possible option:

```bash title="Terminal: install Docker on Debian or Ubuntu (optional)"
sudo apt update
sudo apt install docker.io
sudo systemctl start docker
```

Do not install conflicting Docker packages. If Docker runs but your account cannot access it, read the [Docker Linux instructions](https://docs.docker.com/engine/install/linux-postinstall/). Membership in the Docker group gives root-level access. Make that decision carefully. Alternatively, use a browser playground. Do not run Minikube as root.

Create a new learning profile. Do not reuse a profile that belongs to another project.

```bash title="Terminal: start a Minikube learning profile"
minikube start -p academy-k8s --driver=docker
minikube status -p academy-k8s
```

Sample output:

```text title="Sample output of minikube status"
academy-k8s
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

The exact output can vary.

| Problem | What to check |
|---|---|
| DRV_NOT_DETECTED | Install or configure a supported driver. |
| Cannot connect to the Docker daemon | Check the Docker service and context. |
| Permission denied on the Docker socket | Check the Docker access instructions. |
| dpkg was interrupted | On your own machine, run sudo dpkg --configure -a. Stop if it reports an error. |
| Not enough memory or CPU | Check available resources or use a playground. |

## Step 3 – Send a request to Kubernetes

!!! note "Definition: kubectl"

    kubectl is a command-line client. It sends management requests to the Kubernetes API.

!!! note "Definition: Context"

    A context selects the cluster and identity that kubectl uses.

Define a short shell function named k. It restricts the following commands to your learning context. Do not use a production context.

For Minikube:

```bash title="Terminal: define the k function for Minikube"
k() { minikube -p academy-k8s kubectl -- --context=academy-k8s "$@"; }
```

Minikube can download a compatible kubectl version.

For a new browser playground only:

```bash title="Terminal: define the k function for a browser playground"
kubectl config current-context
LAB_CONTEXT="$(kubectl config current-context)"
k() { kubectl --context="$LAB_CONTEXT" "$@"; }
```

Check that the context belongs to the temporary playground. Stop if it does not.

Now use the same terminal:

```bash title="Terminal: list the Nodes"
k get nodes
```

Sample output:

```text title="Sample output of k get nodes"
NAME          STATUS   ROLES           AGE   VERSION
academy-k8s   Ready    control-plane   2m    v1.xx.x
```

Ready means that the Node reports readiness. A playground can show more Nodes. If no Node is ready, do not start an application yet.

```mermaid
flowchart LR
    T[Terminal] -->|kubectl request| A[API server]
    A -. Node information .-> N[Node]
```

The terminal sends a management request to the API server. It does not open an SSH connection to the Node.

## Step 4 – Create a learning namespace

!!! note "Definition: Namespace"

    A namespace is a name scope for many API objects. It is not a computer or a complete security boundary.

```bash title="Terminal: create the learning namespace"
k create namespace academy-intro
k get namespace academy-intro
```

Expect the namespace to show Active. If it already exists, use it only if it belongs to your own earlier learning session.

??? question "What is the difference between Minikube and kubectl?"

    Minikube creates a learning cluster. kubectl sends management requests to a cluster.

**Success:** At least one Node is Ready and academy-intro is Active. Keep the terminal open. Define k again if you open a new shell for management commands.

**[Next: Run your first application](02-deploy.md)**

## Sources

[Learning environments](https://kubernetes.io/docs/setup/learning-environment/), [Minikube](https://minikube.sigs.k8s.io/docs/start/), [Docker driver](https://minikube.sigs.k8s.io/docs/drivers/docker/) and [Docker access](https://docs.docker.com/engine/install/linux-postinstall/), accessed 2026-12-08. The external playground requires JavaScript. Its interactive session was not tested.
