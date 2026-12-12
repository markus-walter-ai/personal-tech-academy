# Networking basics

## What it is

When one program calls another, DNS finds the address, TCP connects to a port and HTTP carries the request and the answer. Each step can fail on its own, and the error message tells you which one. These basics apply to every distributed system, with or without Kubernetes.

!!! tip "Key idea"

    A request passes DNS, then a TCP connection, then HTTP, and each failure belongs to exactly one of these steps.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do DNS, ports, TCP and HTTP work together, and which layer failed? | 20 min |

*Which levels exist?* Level 1. Deeper topics such as load balancing and service discovery follow later.

## Quick reference

| Message | Failed step | Look at |
|---|---|---|
| could not resolve host | DNS | name, DNS records |
| connection refused or timed out | TCP | port, firewall, running program |
| certificate error | TLS | certificate name, validity, trust |
| HTTP 4xx or 5xx | HTTP | request, service logs |

## Sources

Checked 2026-12-12. [RFC 1034](https://www.rfc-editor.org/rfc/rfc1034), [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293), [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110).
