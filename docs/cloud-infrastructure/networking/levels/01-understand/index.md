# Networking basics: Understand

## What it is

When one program calls another over the network, four layers work together. DNS finds the address and IP carries the packets. TCP opens a reliable connection to a port, and HTTP carries request and answer. Each layer can fail on its own. If you know which layer failed, you know where to look.

!!! tip "Key idea"

    A request passes DNS, then a TCP connection, then HTTP, and each failure belongs to exactly one of these steps.

## Overview

```mermaid
flowchart TD
    D[1. DNS: name to address] --> T[2. TCP: connect to port]
    T --> S[3. TLS: encrypt, for HTTPS]
    S --> H[4. HTTP: request and answer]
    class H ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*In which order does a request travel?* Name lookup, connection, encryption, then the HTTP exchange.

**Your path through this lesson** (20 minutes, no installation needed)

1. How does a name become an address? (4 min)
2. How does a connection reach the right program? (5 min)
3. What does HTTP add? (5 min)
4. Which layer failed? (6 min)

You need only general computer knowledge. **Example used in this lesson:** Billing Service calls `orders.example.com` to read order 42. The outputs come from a real local test.

## Step 1: How does a name become an address?

!!! tip "Key idea"

    DNS translates a name into an IP address, so services keep a stable name while their machines change.

!!! note "Definition: IP address"

    An IP address identifies a machine on a network. **Example:** `10.0.3.17` or `127.0.0.1` for the own machine.

!!! note "Definition: DNS"

    DNS (Domain Name System) translates names into IP addresses. **Example:** `orders.example.com` becomes `10.0.3.17`.

```text title="Terminal: resolve a name with getent"
$ getent hosts localhost
127.0.0.1       localhost
```

| Name | Address today | Address after a move |
|---|---|---|
| `orders.example.com` | `10.0.3.17` | `10.0.8.42` |

*Why use names?* The caller keeps the name; only the DNS entry changes.

??? question "Quick check: What does DNS do?"

    It translates a name into an address. It says nothing about whether the service behind it works.

## Step 2: How does a connection reach the right program?

!!! tip "Key idea"

    TCP opens a reliable connection to one port, and the port selects the program on that machine.

!!! note "Definition: Port"

    A port is a number that selects one program on a machine. **Example:** 443 for HTTPS, 8080 for a test server.

!!! note "Definition: TCP"

    TCP (Transmission Control Protocol) opens a connection and delivers bytes completely and in order.

```text title="Output of curl -v: the TCP connection"
*   Trying 127.0.0.1:8080...
* Connected to localhost (127.0.0.1) port 8080
```

| Address and port | Reaches |
|---|---|
| `10.0.3.17:443` | the HTTPS server of Order Service |
| `10.0.3.17:5432` | a PostgreSQL database on the same machine |

*What does the port decide?* Which program on the machine receives the connection.

??? question "Quick check: The address is right, but nothing listens on the port. What happens?"

    The connection is refused. No HTTP request is sent at all.

## Step 3: What does HTTP add?

!!! tip "Key idea"

    HTTP sends a request with method and path over the connection and gets back a status code and data.

!!! note "Definition: HTTP"

    HTTP is the protocol for requests and answers between programs on the web. HTTPS is HTTP inside an encrypted TLS connection.

Real output of `curl -v http://localhost:8080/orders/42`, shortened:

```text title="Output of curl -v: HTTP request and response"
> GET /orders/42 HTTP/1.1
> Host: localhost:8080
>
< HTTP/1.0 200 OK
< Content-Length: 11
<
{"id": 42}
```

| Status | Meaning |
|---|---|
| 200 | success |
| 401, 403 | caller unknown, or not allowed |
| 404 | path not found |
| 503 | server reached, but service not available |

*What does the status code tell you?* That the server answered; the code says how.

??? question "Quick check: Does HTTP 503 prove a DNS error?"

    No. A 503 is an HTTP answer, so DNS and TCP already worked.

## Step 4: Which layer failed?

!!! tip "Key idea"

    Read the error message to find the failed step: no address, no connection, no TLS, or an HTTP error code.

Real `curl` errors from the same test:

```text title="Output of curl: one error message per layer"
* Could not resolve host: no-such-host.invalid
* connect to 127.0.0.1 port 9999 ... failed: Connection refused
< HTTP/1.0 200 OK
```

| Message | Failed step | Look at |
|---|---|---|
| could not resolve host | DNS | name, DNS records |
| connection refused or timed out | TCP | port, firewall, is the program running? |
| certificate error | TLS | certificate name, validity, trust |
| HTTP 4xx or 5xx | HTTP | the request, the service logs |

*Where do you look first?* At the step the message names.

!!! warning "A lookup is not a health check"

    A working DNS entry does not mean the service is up. A green DNS check can hide a stopped server.

??? question "Quick check: A call times out after 30 seconds without any HTTP status. Which layers are candidates?"

    TCP (firewall drops packets, nothing answers) or a server that accepts the connection but never answers. DNS already worked if an address was tried.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant D as DNS
    participant O as Order Service
    B->>D: 1. orders.example.com?
    D-->>B: 2. 10.0.3.17
    B->>O: 3. TCP connect to port 443, TLS
    B->>O: 4. GET /orders/42
    O-->>B: 5. 200, order 42
```

*What happens during one call?* Lookup, connection with encryption, then the HTTP exchange.

**You can now:**

- explain DNS, IP address, port, TCP and HTTP
- trace one request through the four steps
- assign an error message to the failed step

## Check your understanding

??? question "1. Predict: the DNS entry points to an old machine that is switched off. What error does the caller see?"

    A connection error (refused or timeout) at the TCP step. DNS itself worked.

??? question "2. Classify three errors: 'Could not resolve host', 'Connection refused', 'HTTP 503'."

    DNS, TCP and HTTP in that order. Only the last one means the server answered.

??? question "3. Spot the mistake: 'Our monitoring checks that the DNS name resolves, so the service is healthy.'"

    DNS only proves the name has an address. Check the HTTP answer of the service instead.

??? question "4. Why do services use names instead of IP addresses?"

    Addresses change when machines move or scale. The name stays stable and DNS points it to the current address.

??? question "5. Transfer: a container listens on port 8080, but the caller uses port 80. What happens?"

    The connection to port 80 is refused or reaches another program. The caller must use the port the program listens on.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Related: [Mutual TLS](../../../../security/iam/m2m-auth/mutual-tls/index.md) explains the TLS step in depth.
- Related: [Container basics](../../../containers/index.md)

## Sources

Checked 2026-12-12. The `curl` and `getent` outputs were produced in the authoring session against a local test server.

- [RFC 1034, Domain Name System concepts](https://www.rfc-editor.org/rfc/rfc1034)
- [RFC 9293, Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293)
- [RFC 9110, HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [curl documentation: verbose output](https://everything.curl.dev/usingcurl/verbose/)
