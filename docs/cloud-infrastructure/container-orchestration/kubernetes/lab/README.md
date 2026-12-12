# Kubernetes Lab

This lab creates a temporary Kubernetes cluster with kind. It tests a Deployment, a Service, scaling and Pod replacement.

## Requirements

Install Docker, kind and a compatible kubectl version. See the [kind quick start](https://kind.sigs.k8s.io/docs/user/quick-start/). Do not use production credentials.

## Run the lab

From the repository, open this lab directory. Run:

```bash title="Terminal: run the automated lab"
bash run.sh
```

The script refuses to reuse an existing cluster with the same name. It creates a temporary kubeconfig and removes the cluster when the script exits.

Alternatively, use the existing manual GitHub Actions workflow **Kubernetes reference lab** on main. It creates a temporary cluster on a GitHub-hosted runner. GitHub Actions limits apply. The normal documentation build does not execute this lab.

## What the script tests

1. Apply [manifest.yml](manifest.yml).
2. Wait for two ready Deployment replicas.
3. Start a client Pod and check the response content through the Service.
4. Scale to three replicas.
5. Delete one selected lab Pod and check that three replicas become ready.
6. Remove the cluster and temporary configuration.

The script is [run.sh](run.sh). It uses the learning image tag, not a verified production digest. The expected HTTP check is a successful wget operation with the expected page content. The script does not prove production availability.

The automated lab uses namespace academy-lab. The manual course uses academy-intro. Do not mix their contexts.

The script and cluster execution were not tested in this revision.
