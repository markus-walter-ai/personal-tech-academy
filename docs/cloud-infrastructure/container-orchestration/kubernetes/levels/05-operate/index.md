# Kubernetes: Operate

## What it is

Operating Kubernetes means keeping applications useful for customers after they are deployed. You notice failures from what customers see, find the cause from evidence and restore the service. You also scale before load becomes a problem and survive planned maintenance and lost machines. Finally, you limit what each person and each Pod is allowed to do.

!!! tip "Key idea"

    Measure what customers see, act on evidence, and design capacity and permissions so that one failure stays small.

## Overview

```mermaid
flowchart TD
    M[1. Customer measurement] --> I[2. Investigate safely]
    I --> W[3. Worked incident]
    W --> S[4. Scale with metrics]
    S --> F[5. Survive Node loss]
    F --> P[6. Limit permissions]
    class M ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does an operator do, from alarm to prevention?* The first three steps handle an incident. The last three prevent the next one.

- **Customer measurement:** numbers that show whether customers can use the service.
- **Investigate safely:** read evidence before you change anything.
- **Worked incident:** one real chain from a bad release to HTTP 503 errors.
- **Scale with metrics:** let Kubernetes add Pods, and know when that does not help.
- **Survive Node loss:** keep enough Pods during maintenance and failures.
- **Limit permissions:** control API access and network traffic.

**Your path through this lesson** (55 minutes, no installation needed)

1. How do you know customers are affected? (8 min)
2. How do you investigate without making it worse? (10 min)
3. Why do customers get 503 when Pods are Running? (10 min)
4. Why does scaling not always add capacity? (10 min)
5. How do you survive maintenance and Node loss? (9 min)
6. Who may do what, and who may talk to whom? (8 min)

You need [Level 4](../04-build/index.md). **Example used in this lesson:** the fictional Order Service runs in production with three Pods and a database. At 10:00 a new version goes live. At 10:05 customers report errors.

## Step 1: How do you know customers are affected?

!!! tip "Key idea"

    Watch numbers that describe what customers experience, not only whether Pods are green.

All Pods can show `Running` while every order fails. So the first signal must come from the customer side: how many requests succeed, and how fast.

!!! note "Definition: Service level indicator (SLI)"

    An SLI is a measured number that shows how well a service works for its users. **Example:** the share of order requests that succeed.

!!! note "Definition: Service level objective (SLO)"

    An SLO is a target for an SLI over a period. **Example:** 99.9% of valid order requests succeed over 30 days.

| Measurement | 09:55, before release | 10:05, after release |
|---|---|---|
| Successful requests | 99.9% | 0% |
| Ready Pods | 3 | 0 |
| Requests per second | 100 | 100 |

*What changed, and what did not?* Errors rose while traffic stayed the same. So extra load is not the cause; the release at 10:00 is the first suspect.

??? question "Quick check: All Pods are Running, but the success rate fell to 0%. Is the service healthy?"

    No. The SLI shows that every customer request fails. Pod status alone does not show customer impact.

## Step 2: How do you investigate without making it worse?

!!! tip "Key idea"

    Read the state, events and logs first, then choose the smallest action that reduces customer impact.

Restarting Pods at random can destroy evidence and make an outage worse. Read first. All commands below only read.

!!! note "Definition: Mitigation"

    A mitigation reduces customer impact quickly, without necessarily removing the cause. **Example:** roll back to the last working version.

!!! note "Definition: Root cause analysis"

    Root cause analysis finds why an incident happened and what change prevents it next time. It starts after the service works again.

```text title="Terminal: read-only investigation commands"
$ kubectl -n orders get deployment,pods
$ kubectl -n orders get events --sort-by=.metadata.creationTimestamp
$ kubectl -n orders describe pod POD_NAME
$ kubectl -n orders logs POD_NAME --previous --tail=50
```

The last command reads the logs of the previous, crashed container.

| Pod shows | Meaning | Look at |
|---|---|---|
| `CrashLoopBackOff` | container starts and exits again and again | `logs --previous`, exit code |
| `OOMKilled` | container used more memory than its limit | memory limit and usage |
| `Running`, not ready | readiness probe fails | probe events, application logs |
| `Pending` | no Node has room | scheduling events, requests |

*Which evidence belongs to which symptom?* The status names the symptom. The logs and events show the cause.

??? question "Quick check: A Pod is in CrashLoopBackOff. Which command shows why the container exited?"

    `kubectl logs POD_NAME --previous`. It shows the output of the crashed container, not the new one that is starting.

## Step 3: Why do customers get 503 when Pods are Running?

!!! tip "Key idea"

    If no Pod passes its readiness probe, the Service has no ready endpoints, and the gateway answers 503.

Back to the Order Service. Version 2 became ready at 10:00, so the rollout replaced all old Pods. But version 2 never returns its database connections. At 10:05 the database refuses new connections. Every readiness probe checks the database, so all Pods fail it at once.

```mermaid
flowchart TD
    R[Release at 10:00] --> C[Connections never returned]
    C --> P[Readiness probe fails]
    P --> E[No ready endpoints]
    E --> G[Gateway returns 503]
    class G fail
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*How does one bug become customer errors?* Each box causes the next. This is one possible chain; a 503 can have other causes.

```text title="Terminal: EndpointSlice readiness and application log"
$ kubectl -n orders get endpointslices -l kubernetes.io/service-name=order-service \
    -o jsonpath='{.items[*].endpoints[*].conditions.ready}'
false false false
$ kubectl -n orders logs order-service-5f6d8-abcde --tail=1
ERROR database refused connection: too many connections
```

All three endpoints are listed, but none is ready, so the Service sends no traffic. The log names the cause. Mitigation: roll back to version 1, if version 2 did not change the database schema. Then check the success rate again. Root cause analysis adds a load test that holds traffic for longer than five minutes.

??? question "Quick check: After the rollback, all Pods are ready. Can you close the incident?"

    Not yet. First check that the customer success rate is back to normal. Then do the root cause analysis.

## Step 4: Why does scaling not always add capacity?

!!! tip "Key idea"

    The autoscaler adds Pods when CPU use is high, but they help only if Nodes and the database have room.

!!! note "Definition: Horizontal Pod Autoscaler (HPA)"

    An HPA changes the replica count of a Deployment from a metric. **Example:** CPU use relative to the CPU request.

!!! note "Definition: Node autoscaling"

    Node autoscaling adds or removes Nodes. It works separately from the HPA, which only changes the Pod count.

Example: six Order Pods each request 200m CPU and use 150m. That is 75% of the request. The HPA target is 50%.

`desired = ceil(current replicas × current use / target) = ceil(6 × 75 / 50) = 9`

```yaml title="YAML manifest: HorizontalPodAutoscaler for the Order Service"
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: {name: order-service, namespace: orders}
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: order-service}
  minReplicas: 3
  maxReplicas: 12
  metrics:
    - type: Resource
      resource: {name: cpu, target: {type: Utilization, averageUtilization: 50}}
```

<div class="academy-widget" data-academy-widget="hpa">
  <h3>Try it: HPA calculation</h3>
  <p>Change the replica count, current CPU utilization and target utilization.</p>
  <p class="academy-fallback">Example: ceil(6 × 75 / 50) = 9. Actual HPA behavior also depends on replica limits, metrics and scaling rules.</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

| The HPA wants 9 Pods, but | Result |
|---|---|
| Nodes have no free capacity | new Pods stay `Pending` until Node autoscaling adds a Node |
| containers have no CPU request | no utilization value, the HPA does nothing |
| the database is the bottleneck | 9 Pods send more load to the same database |

*Why can more Pods fail to help?* The HPA only changes a number. Room on Nodes and in the database must exist too.

??? question "Quick check: Six Pods use 75% of their CPU requests, the target is 50%. How many Pods does the HPA request?"

    Nine, from ceil(6 × 75 / 50). Check that the Nodes and the database can handle nine.

## Step 5: How do you survive maintenance and Node loss?

!!! tip "Key idea"

    A disruption budget slows down planned evictions, but only Pods spread over several failure domains survive a sudden loss.

!!! note "Definition: PodDisruptionBudget (PDB)"

    A PDB sets how many Pods must stay available during planned evictions. **Example:** a Node is drained for maintenance.

!!! note "Definition: Failure domain"

    A failure domain is a group of machines that can fail together. **Example:** one Node, or one zone (a separate data center of a cloud region).

```yaml title="YAML manifest: PodDisruptionBudget for the Order Service"
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: order-service, namespace: orders}
spec:
  minAvailable: 4
  selector:
    matchLabels: {app: order-service}
```

With six healthy Pods, this budget allows two planned evictions at a time. With four left, it blocks the next one until a replacement is ready.

| Event | Does the PDB help? |
|---|---|
| Node drained for an upgrade | yes, evictions wait for the budget |
| Node loses power | no, its Pods are gone at once |
| Someone deletes a Pod directly | no, direct deletion skips the budget |

*Which events does the budget control?* Only planned evictions. Against sudden loss, spread Pods over zones and keep spare capacity.

!!! warning "A PDB is not an availability guarantee"

    If all six Pods run on one Node, a single power failure stops the service, whatever the budget says.

??? question "Quick check: Can a PDB prevent the sudden loss of a Node?"

    No. It only limits planned evictions. Spreading Pods and spare capacity protect against sudden failures.

## Step 6: Who may do what, and who may talk to whom?

!!! tip "Key idea"

    Role-based access control limits who may change objects in the API, and network policies limit which Pods may connect.

Namespaces only group objects. They do not restrict anything by themselves. Two separate controls do that. Each Pod also runs under an identity for the API, called a ServiceAccount. Give it only the permissions it needs.

!!! note "Definition: Role-based access control (RBAC)"

    RBAC grants API permissions through roles. **Example:** the Order team may update Deployments in `orders`, but nothing in other namespaces.

!!! note "Definition: NetworkPolicy"

    A NetworkPolicy allows selected network connections to or from Pods. It works only if the network plugin supports it.

```yaml title="YAML manifest: NetworkPolicy that allows only the gateway"
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: order-service-ingress, namespace: orders}
spec:
  podSelector: {matchLabels: {app: order-service}}
  policyTypes: [Ingress]
  ingress:
    - from:
        - podSelector: {matchLabels: {app: gateway}}
      ports: [{port: 8080}]
```

| Connection to Order Service | Result |
|---|---|
| gateway Pod, port 8080 | allowed |
| any other Pod in `orders` | blocked |
| same rule, plugin without policy support | allowed, the rule has no effect |

*Who may connect?* Only the gateway. Test both an allowed and a blocked connection, because an unsupported plugin ignores the policy silently.

??? question "Quick check: You create a NetworkPolicy, but blocked Pods can still connect. What is a likely cause?"

    The cluster's network plugin does not enforce network policies. The object exists, but nothing applies it.

## Putting it together

```mermaid
sequenceDiagram
    participant C as Customers
    participant O as Operator
    participant K as Kubernetes
    C->>O: 1. success rate falls to 0%
    O->>K: 2. read events, logs, endpoints
    O->>K: 3. roll back to version 1
    C->>O: 4. success rate back to 99.9%
    O->>K: 5. add test, HPA, PDB, policies
```

*What happens from alarm to prevention?* The operator measures, reads evidence, mitigates, confirms with customers, then prevents the next incident.

**You can now:**

- detect customer impact with an SLI and judge it against an SLO
- investigate an incident with read-only commands and pick a mitigation
- trace a 503 from a bad release to missing endpoints
- calculate an HPA result and name what limits it
- explain what a PDB, RBAC and a NetworkPolicy do and do not protect

## Check your understanding

??? question "1. What is the difference between mitigation and root cause analysis?"

    Mitigation reduces customer impact now, for example by a rollback. Root cause analysis later finds why it happened and prevents it next time.

??? question "2. Predict: the readiness probe of every Order Pod fails. What does a customer receive through the gateway?"

    HTTP 503. The Service has no ready endpoints, so the gateway has no backend.

??? question "3. Spot the mistake: 'The Pods restart constantly, so we restart them again until it works.'"

    Restarting destroys evidence and fixes nothing. Read `logs --previous` and the events first, then fix the cause.

??? question "4. The HPA wants 9 Pods, but 3 new Pods stay Pending. Why?"

    The Nodes have no free capacity for their requests. Node autoscaling or more Nodes must add room.

??? question "5. Why can an HPA do nothing even though CPU use is high?"

    The containers may have no CPU request, so no utilization exists. Or the HPA has already reached `maxReplicas`.

??? question "6. Transfer: all Order Pods run in one zone with a PDB of minAvailable 4. The zone fails. What happens?"

    All Pods stop. A PDB only controls planned evictions; spreading over zones protects against this.

??? question "7. Does creating a NetworkPolicy always block traffic?"

    No. Only a network plugin that supports policies enforces it. Test a blocked connection to be sure.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Architect path: [Decide](../03-decide/index.md), including the optional part "With operations experience".
- Reference: [Kubernetes knowledge overview](../../knowledge.md)

## Sources

Checked 2026-12-12. Official Kubernetes documentation. Scenarios, numbers and command outputs are teaching illustrations; no production or live-cluster operation was performed.

- [Debug running Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/) and [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [Using RBAC authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
