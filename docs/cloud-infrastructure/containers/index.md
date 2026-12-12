# Container basics

## What it is

A container runs a program with everything it needs in an isolated environment. It starts from an image, a read-only package that is the same in every environment. Containers are the unit that Kubernetes and Amazon ECS run.

!!! tip "Key idea"

    An image is the frozen package, a container is a running copy of it, and a registry stores the images.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What are image, container and registry, and how do containers differ from VMs? | 20 min |

*Which levels exist?* Level 1. Build, registry operations, runtime and supply chain security follow later. Next topic: [Kubernetes](../container-orchestration/kubernetes/index.md).

## Quick reference

| Term | Meaning |
|---|---|
| image | read-only package with program, libraries and start command |
| container | running instance of an image |
| registry | stores and delivers images |
| tag (`:1.4`) | movable label |
| digest (`@sha256:…`) | exact, unchangeable content |

**Rule:** the image holds the program; configuration, secrets and data come from the environment.

## Sources

Checked 2026-12-12. [OCI Image Format](https://github.com/opencontainers/image-spec/blob/main/spec.md), [Kubernetes: container images](https://kubernetes.io/docs/concepts/containers/images/).
