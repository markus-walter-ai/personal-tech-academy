# Container basics: Understand

## What it is

A container runs a program together with everything it needs, such as libraries and runtime, in an isolated environment. The package it starts from is called an image. The image is the same everywhere, so the program behaves the same on a laptop, in test and in production. Containers are the unit that platforms like Kubernetes and Amazon ECS run.

!!! tip "Key idea"

    An image is the frozen package, a container is a running copy of it, and a registry stores the images.

## Overview

```mermaid
flowchart LR
    B[Build] -->|push| R[Registry]
    R -->|pull| C[Container runs]
    class R infra
    class C ok
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*How does a program get from build to running?* It is built into an image, stored in a registry and started as a container.

**Your path through this lesson** (20 minutes, no installation needed)

1. What is the difference between image and container? (5 min)
2. How do you name an exact image version? (5 min)
3. How is a container different from a virtual machine? (5 min)
4. What does not belong in the image? (5 min)

You need general software development knowledge. **Example used in this lesson:** the fictional Order Service, packaged as an image.

## Step 1: What is the difference between image and container?

!!! tip "Key idea"

    You build an image once and can start many containers from it, like many processes from one program file.

!!! note "Definition: Image"

    An image is a read-only package with the program, its libraries and its start command. **Example:** `order-service:1.4`.

!!! note "Definition: Container"

    A container is a running (or stopped) instance of an image, isolated from other processes.

A minimal build file for the Order Service:

```dockerfile title="Dockerfile: minimal build file for the Order Service"
FROM python:3.13-slim
COPY app/ /app
RUN pip install -r /app/requirements.txt
CMD ["python", "/app/main.py"]
```

| | Image | Container |
|---|---|---|
| state | read-only, unchanging | running, has its own writable layer |
| how many | one per version | any number from one image |

*How do image and container relate?* One image, many containers.

??? question "Quick check: You start three containers from order-service:1.4. How many images exist?"

    One. All three containers run from the same image.

## Step 2: How do you name an exact image version?

!!! tip "Key idea"

    A tag is a movable label, while a digest is a fingerprint that always means exactly the same content.

!!! note "Definition: Registry"

    A registry stores and delivers images. **Example:** Docker Hub, Amazon ECR, GitHub Container Registry.

!!! note "Definition: Digest"

    A digest is a SHA-256 fingerprint of an image's content. The same digest always means the same bytes.

```text title="Image references: by tag and by digest"
registry.example.com/shop/order-service:1.4
registry.example.com/shop/order-service@sha256:7d46a3224fadd80e7db2d28344da4cd84f715ea00a2f8ff1cfd2728144de139a
```

| Reference | Can point to new content later? |
|---|---|
| `:latest` | yes, every push may move it |
| `:1.4` | yes, if someone pushes again with that tag |
| `@sha256:7d46…` | no, never |

*Which reference is reproducible?* Only the digest.

??? question "Quick check: Why is a digest useful?"

    It identifies exact content. A deployment by digest runs the same bytes that were tested.

## Step 3: How is a container different from a virtual machine?

!!! tip "Key idea"

    Containers share the host's kernel and are isolated processes, while a virtual machine brings its own kernel.

!!! note "Definition: Kernel"

    The kernel is the core of the operating system. It manages processes, memory, files and network.

```mermaid
flowchart TD
    subgraph Host[One host]
        K[Shared kernel] --> C1[Container A]
        K --> C2[Container B]
    end
```

*What do containers share?* The kernel of the host. Each container sees only its own files, processes and network.

| | Container | Virtual machine |
|---|---|---|
| own kernel | no, shared | yes |
| start time | seconds or less | tens of seconds |
| isolation | process-level | stronger, hardware-level |

*When do you pick which?* Containers for density and speed; virtual machines when you need a separate kernel or stronger isolation.

??? question "Quick check: Why are containers not virtual machines?"

    They share the host kernel and are isolated processes. A virtual machine runs its own kernel.

## Step 4: What does not belong in the image?

!!! tip "Key idea"

    The image holds the program; configuration, secrets and data come from the environment at start.

```text title="Terminal: start a container with configuration and a volume"
docker run \
  -e DATABASE_URL=postgres://orders-db:5432/orders \
  -v order-data:/var/lib/orders \
  registry.example.com/shop/order-service:1.4
```

| Item | Where it belongs |
|---|---|
| program and libraries | image |
| configuration per environment | environment variables or config files |
| passwords and keys | secret manager, injected at start |
| business data | a database or volume outside the container |

*What lives where?* The image stays the same in every environment; everything that differs comes from outside.

!!! warning "A container's own files are not durable"

    Data written inside a container disappears when it is replaced. An image is never a backup of data.

??? question "Quick check: Why should a database password not be built into the image?"

    Everyone who can pull the image can read it, and changing it needs a new image. Inject it at start instead.

## Putting it together

```mermaid
sequenceDiagram
    participant D as Developer
    participant R as Registry
    participant P as Platform
    D->>R: 1. push order-service:1.4 (digest 7d46…)
    P->>R: 2. pull by digest
    Note over P: start container with config and secrets
    P-->>D: 3. Order Service runs
```

*What happens from build to run?* The image is pushed once, pulled by digest and started with environment-specific settings.

**You can now:**

- tell image, container and registry apart
- explain why a digest is reproducible and a tag is not
- compare containers with virtual machines
- say what stays out of the image

## Check your understanding

??? question "1. Classify: registry, image, running process, persistent order data."

    Registry stores images. Image is the package. The running process is the container. Order data lives outside, in a database or volume.

??? question "2. Predict: someone pushes a new image as order-service:1.4. A deployment by tag restarts. What runs?"

    The new image. A deployment by digest would still run the old, tested one.

??? question "3. Spot the mistake: 'We keep customer uploads inside the container, our image is our backup.'"

    Container files are lost on replacement, and an image is not a data backup. Use a volume or object storage.

??? question "4. Why can containers start faster than virtual machines?"

    They do not boot their own kernel. Starting a container starts an isolated process.

??? question "5. Transfer: the same image runs in test and production. How do they connect to different databases?"

    Through configuration from the environment, for example a different `DATABASE_URL` per environment.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next topic: [Kubernetes](../../../container-orchestration/kubernetes/index.md) runs many containers across machines.
- Related: [Networking basics](../../../networking/index.md)

## Sources

Checked 2026-12-12. Official documentation; the build file, commands and digest are illustrative and were not executed.

- [OCI Image Format Specification](https://github.com/opencontainers/image-spec/blob/main/spec.md)
- [Docker: Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Docker: image digests](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier)
- [Kubernetes: container images](https://kubernetes.io/docs/concepts/containers/images/)
