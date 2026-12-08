# Level 4 – Operate Kubernetes in production

A running Pod is not enough. Customers need a working application. When an application fails, you need to find the cause, restore the service and verify the result.

Imagine that our Order Service runs in production. It uses three Pods and a database. At 10:00, a new version goes live. At 10:05, customers report HTTP 503 errors. How do you find the problem?

This chapter explains how to investigate incidents, plan capacity and protect the application. You can study all scenarios without a cluster. Use only a dedicated test cluster for experiments.

## 1. Start with the customer

!!! note "Definition: Incident"

    An incident is an event that disrupts a service or threatens its normal operation.

!!! note "Definition: Service Level Indicator (SLI)"

    An SLI is a measurement of a service's behavior.

    **Example:** The percentage of valid Order API requests that return a successful response.

!!! note "Definition: Service Level Objective (SLO)"

    An SLO is a target for an SLI over a specified period.

    **Example:** At least 99.9% of valid requests succeed over 30 days.


The goal is not to make all Pods green. The goal is to restore the customer's ability to use the service.

Our fictional example starts with these measurements:

| Measurement | Before release | After release |
|---|---:|---:|
| HTTP error rate | 0.1% | 20% |
| Ready Pods | 3 | 0 |
| Requests per second | 100 | 100 |

The HTTP error rate increased. The traffic did not increase. The release time suggests a possible cause. It does not prove that the release caused the failure.

!!! note "Definition: Observability"

    Observability is the ability to understand a system's behavior from its outputs. Common outputs are metrics, logs and traces.

!!! note "Definition: Metrics"

    Metrics are numerical measurements over time.

    **Example:** Request rate, error rate and memory use.

!!! note "Definition: Logs"

    Logs are records of events from a program or system.

!!! note "Definition: Trace"

    A trace records the path of a request through a system. It can show which component caused a delay.


Use these signals together. A graph may show a problem. Logs may explain it. A trace may locate the slow component.

## 2. Investigate before changing anything

!!! note "Definition: Mitigation"

    Mitigation is an action that reduces the impact of an incident. It does not necessarily remove the original cause.

!!! note "Definition: Root cause analysis (RCA)"

    Root cause analysis examines why an incident happened and how to reduce the chance of recurrence.


In production, use the authorized incident process. Check permissions, scope and change approval before taking action. The commands below are read-only illustrations. Replace LAB_CONTEXT with the name of your verified test context.

```bash
kubectl --context LAB_CONTEXT -n academy-intro get deployments,pods,services
kubectl --context LAB_CONTEXT -n academy-intro get events --sort-by=.metadata.creationTimestamp
kubectl --context LAB_CONTEXT -n academy-intro get endpointslices
```

Start with the overall state. Then inspect a specific Pod.

```bash
kubectl --context LAB_CONTEXT -n academy-intro describe pod POD_NAME
kubectl --context LAB_CONTEXT -n academy-intro logs POD_NAME --tail=100
kubectl --context LAB_CONTEXT -n academy-intro logs POD_NAME --previous --tail=100
```

The last command reads logs from the previous container instance if one exists. If the Pod has several containers, specify the relevant container with -c.

Events can show scheduling problems and failed health checks. Logs can show application exceptions. Do not copy production credentials or customer information into public notes.

```mermaid
flowchart TD
    A[Customer reports errors] --> B[Check SLI and recent changes]
    B --> C[Check Pods and events]
    C --> D[Check logs and endpoints]
    D --> E[Select a mitigation]
    E --> F[Verify customer recovery]
    F --> G[Investigate root cause]
```

The arrows show a possible investigation order. You may repeat a step when new evidence becomes available.

## 3. Understand common failure states

!!! note "Definition: CrashLoopBackOff"

    CrashLoopBackOff indicates that Kubernetes is delaying another container restart after repeated failures.

!!! note "Definition: ImagePullBackOff"

    ImagePullBackOff indicates that Kubernetes cannot obtain an image and waits before another attempt.

!!! note "Definition: OOMKilled"

    OOM means out of memory. OOMKilled indicates that the system killed a container process because of a memory condition.


These words identify symptoms. They do not always identify the root cause.

| Observation | Possible cause | Evidence to examine |
|---|---|---|
| Pending, no Node | Insufficient requested resources or placement constraints | Scheduling events |
| ImagePullBackOff | Wrong image, unavailable registry or denied access | Events and image reference |
| CrashLoopBackOff | Application exits or repeated probe failures | Previous logs and termination state |
| OOMKilled | Memory limit or memory pressure | Last container state and memory metrics |
| Running, not Ready | Failed readiness probe | Conditions, probe events and logs |
| HTTP 503 | Gateway or application cannot serve a request | Gateway logs, Service endpoints and application logs |

A restart can temporarily hide the original symptom. It can also make a failure worse. Find the evidence first.

## 4. Worked incident: HTTP 503 after a release

Assume the new Order Service version fails its readiness check. The application tries to connect to a database with an incorrect configuration.

The kubelet reports that the Pods are not ready. The EndpointSlices show no ready endpoints. The gateway has no suitable backend. It returns HTTP 503.

```mermaid
flowchart LR
    R[New release] --> C[Incorrect DB configuration]
    C --> P[Readiness checks fail]
    P --> E[No ready endpoints]
    E --> G[Gateway returns 503]
```

This is one possible chain of events. An actual 503 does not prove that there are no ready endpoints.

Check the evidence in this order:

1. Compare the release time with the error rate.
2. Check the Deployment revision and available replica count.
3. Check Pod readiness conditions and events.
4. Read the relevant application logs.
5. Check the Service selector and EndpointSlices.
6. Verify whether the database is reachable.

Suppose the evidence confirms that version 2 uses an invalid configuration. An authorized rollback to version 1 may restore the service. First check whether version 2 changed the database schema. A rollback of a Deployment cannot undo that change.

After mitigation, measure the error rate again. Check the endpoint count and perform a safe functional request. An accepted rollout command is not enough.

Record the cause and the conditions that allowed it. For example, add a configuration validation test and a staged release check. Verify that the new test detects the same fault.

??? question "The Pods are Running. Can you close the incident?"

    No. Check readiness, network access and the customer-facing SLI. The application can run and still return errors.

## 5. Scale with measurements

!!! note "Definition: Horizontal Pod Autoscaler (HPA)"

    An HPA changes the replica count of a workload based on configured metrics.

!!! note "Definition: Metrics API"

    A Metrics API provides measurements to components such as the HPA. A resource metrics provider is necessary for CPU-based autoscaling.


Suppose six Order Pods request 200m CPU each. They use 150m CPU each on average. The average CPU utilization relative to requests is 75%.

You configure an HPA target of 50%. The simplified calculation is:

`desired replicas = ceil(current replicas × current utilization / target utilization)`

`ceil(6 × 75 / 50) = 9`

The desired result is nine replicas. The actual algorithm also considers limits, missing metrics, readiness, tolerance and scaling behavior.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: order-service
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: order-service
  minReplicas: 3
  maxReplicas: 12
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 50
```

This illustrative manifest needs an existing Deployment and a working resource metrics API. Each relevant container needs a CPU request for the utilization calculation. Do not apply it to the starter NGINX lab without adapting the name and namespace.

An HPA can request nine Pods. It cannot provide nine suitable execution slots by itself. If Nodes lack resources, new Pods can stay Pending.

!!! note "Definition: Node autoscaling"

    Node autoscaling changes the cluster's Node capacity. It is separate from changing the number of Pods.


Also check database capacity. Nine Order Pods can send more requests to the same database. Extra Pods do not fix every bottleneck.


<div class="academy-widget" data-academy-widget="hpa">
  <h3>Try it: HPA calculation</h3>
  <p>Change the replica count, current CPU utilization and target utilization.</p>
  <p class="academy-fallback">Example: ceil(6 × 75 / 50) = 9. Actual HPA behavior also depends on replica limits, metrics and scaling rules.</p>
  <p class="academy-caption">Simplified learning model. No real cluster operation.</p>
</div>

## 6. Plan for maintenance and failure

!!! note "Definition: Failure domain"

    A failure domain is a group of resources that can fail together.

    **Example:** One physical host or one availability zone.

!!! note "Definition: Availability zone"

    An availability zone is a provider-defined location with a degree of failure isolation.

!!! note "Definition: PodDisruptionBudget (PDB)"

    A PDB limits certain voluntary Pod evictions through the Eviction API. It does not protect against every failure.


For six healthy Order Pods, a PDB with minAvailable: 4 can permit two voluntary evictions under suitable conditions. If only four healthy Pods remain, the budget can block another voluntary eviction.

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: order-service
spec:
  minAvailable: 4
  selector:
    matchLabels:
      app: order-service
```

A PDB does not prevent a direct Pod deletion or a sudden Node failure. Deployment rolling updates have their own update strategy. Do not treat a PDB as a guarantee of application uptime.

!!! note "Definition: Topology spread constraints"

    Topology spread constraints guide Pod placement across groups of Nodes, such as zones or hosts.


Three Pods on one Node share one failure domain. Spread the Pods over suitable Nodes when you need protection from a Node failure. Plan enough capacity to continue after losing a domain.

```mermaid
flowchart TD
    subgraph A[Zone A]
      P1[Order Pod 1]
      P2[Order Pod 2]
    end
    subgraph B[Zone B]
      P3[Order Pod 3]
      P4[Order Pod 4]
    end
    S[Service] --> P1
    S --> P2
    S --> P3
    S --> P4
```

This diagram shows four Pods in two zones. If Zone A fails, two Pods can remain. They need enough capacity to handle the required load. The database and network path also need suitable failure protection.

## 7. Protect the cluster and the application

!!! note "Definition: Role-Based Access Control (RBAC)"

    RBAC grants permissions to use the Kubernetes API through roles and bindings.

!!! note "Definition: ServiceAccount"

    A ServiceAccount provides an identity for processes that run in Pods and need to access the Kubernetes API.

!!! note "Definition: NetworkPolicy"

    A NetworkPolicy controls selected network connections to or from Pods. The cluster network implementation must support its enforcement.

!!! note "Definition: Least privilege"

    Least privilege means granting only the permissions that an identity needs for its task.


Use a dedicated identity for each application that needs API access. Do not give the Order Service administrative permissions. If it does not need the Kubernetes API, disable automatic token mounting where appropriate.

Namespaces separate names. RBAC controls API access. NetworkPolicy controls supported network traffic. These controls solve different problems. A namespace alone is not a strong security boundary.

For the Order Service, allow only required communication. For example, allow its database connection and required DNS access. Test both allowed and denied connections. A NetworkPolicy object without a supporting network implementation does not enforce the policy.

Use approved images and identify production images by verified digest when possible. A digest identifies image content. A tag can point to different content over time. Do not store credentials in Git. Plan how to rotate credentials and audit privileged actions.

## 8. Production checklist and self-check

Before a release, check the following:

- The new version has meaningful readiness checks.
- There is enough capacity for the rollout.
- The application can tolerate mixed versions during the update.
- The rollback and database migration plans are compatible.
- The team can observe customer-facing errors and latency.
- The responsible team knows how to restore the application.

??? question "Six Pods use 75% of their CPU requests. The target is 50%. How many Pods does the simplified HPA calculation request?"

    Nine. Check the real HPA limits and metrics. Also check Node capacity and database capacity.

??? question "Can a PDB prevent the sudden loss of a Node?"

    No. It limits certain voluntary evictions. Use placement, capacity and recovery design for unexpected failures.

??? question "What is the difference between mitigation and root cause analysis?"

    Mitigation reduces the current impact. Root cause analysis investigates the cause and leads to preventive actions.

You complete this level when you can investigate two different incidents, select a justified mitigation and verify recovery. You should also be able to explain HPA, PDB and security limits. A simulated incident is useful practice. Production competence requires actual evidence.

[Exercises](practice.md) · [Interview questions](interview.md) · [Quiz](quiz.md) · [Level 5](../05-expertise/index.md)

## Sources

Primary references accessed 2026-12-08. All scenarios and numerical values are illustrative. No production operation was performed.

- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Resources](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Topology spread](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
