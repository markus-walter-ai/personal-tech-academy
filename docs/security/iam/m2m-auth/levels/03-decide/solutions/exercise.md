# Exercise solution: ADR for a payment integration

| Question | Order service to payment service | Payment service to external provider |
|---|---|---|
| 1. Receiver accepts? | own new API: open | API key only: decided |
| 2. Platform identity? | Kubernetes service accounts exist | not usable for an external API |
| 3. How many callers? | one caller now, more later | one caller |
| 4. Copied credential risk? | high: payments | high, but the receiver limits the choice |
| 5. Team can operate? | a service mesh issues certificates automatically | secret manager with rotation |

**ADR**

- **Context:** order service and payment service run on Kubernetes. The payment service calls an external provider that accepts only API keys. A copied credential must not allow payments.
- **Options:** API keys, OAuth bearer tokens, mutual TLS through a service mesh, DPoP-bound tokens.
- **Decision:** internal calls use mutual TLS from the service mesh. The payment service allows only the identity of the order service for `POST /payments`. The external call uses an API key from a secret manager, limited to the needed operations and rotated every 90 days.
- **Consequences:** certificates rotate automatically, but the mesh must be monitored for expiry and policy errors. The external key remains a bearer secret; monitor its use and rotate it after any suspicion.
