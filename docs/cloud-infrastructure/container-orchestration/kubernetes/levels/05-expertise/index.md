# Level 5 – Design an enterprise Kubernetes platform

A Kubernetes cluster is only one part of a production platform. A company also needs a delivery process, secure identities, reliable data storage, monitoring and people who operate the system.

Imagine that ten teams own 40 applications. One team owns our Order Service. The teams need to release changes independently. The company needs a reliable way to control risk, cost and security.

This chapter develops an architecture for that fictional company. It is a design exercise, not a production-ready blueprint.

## 1. Start with requirements, not cluster count

!!! note "Definition: Platform engineering"

    Platform engineering provides shared technical capabilities that help application teams develop, deliver and operate software.

!!! note "Definition: Architecture Decision Record (ADR)"

    An ADR records a significant design decision. It explains the context, alternatives, decision and consequences.


Start by asking what the system must achieve. Do not select multiple clusters or multiple regions only because they sound more reliable.

Assume that the Order Service has these design targets:

| Requirement | Illustrative target |
|---|---|
| Availability | 99.9% successful valid requests over 30 days |
| Recovery after a major failure | Within 60 minutes |
| Acceptable data loss | At most 15 minutes of committed data |
| Release process | Independent, traceable changes |
| Isolation | Production separate from development; untrusted workloads isolated |

These are assumptions for a teaching exercise. Actual requirements must come from business owners, security teams and operations.

!!! note "Definition: Recovery Time Objective (RTO)"

    RTO is the target maximum time to restore a service after a disruption.

!!! note "Definition: Recovery Point Objective (RPO)"

    RPO is the target maximum amount of data loss, expressed as time.


If the database fails at 12:00, a 15-minute RPO requires recovery of data at least up to 11:45. A 60-minute RTO requires the service to recover by 13:00 under the agreed failure assumptions. Both targets must be tested.

## 2. Decide where to place the boundaries

!!! note "Definition: Multi-tenancy"

    Multi-tenancy means that different teams or organizations share infrastructure.

!!! note "Definition: Trust boundary"

    A trust boundary separates components or groups with different security assumptions.

!!! note "Definition: Blast radius"

    Blast radius describes how much of a system can be affected by a failure or harmful change.


One cluster with separate namespaces is simple to operate. However, the teams share the control plane and other cluster components. A cluster-wide failure can affect many teams.

Separate production and non-production clusters reduce some shared risks. Dedicated clusters can provide stronger separation for workloads with different trust requirements. They also add upgrade, monitoring, capacity and support work.

| Option | Benefit | Cost or risk |
|---|---|---|
| One shared cluster | Simple shared operations | Large shared failure and security exposure |
| Separate production and non-production clusters | Better separation of test and production changes | More infrastructure and operations |
| Additional dedicated clusters | Can reduce shared risks for sensitive or untrusted workloads | More cost, policy and upgrade work |

Namespaces are useful within a trust boundary. They do not make untrusted workloads safe by themselves. Evaluate network isolation, workload security, identities and provider boundaries.

For this example, choose separate production and non-production environments. Put workloads with incompatible trust requirements in dedicated environments after security review. This is a starting decision, not a universal rule.

```mermaid
flowchart TD
    Teams[Application teams] --> NP[Non-production cluster]
    Teams -->|Approved release| P[Production cluster]
    U[Untrusted workloads] --> D[Dedicated environment]
    P --> DB[(Production data service)]
```

The solid arrows represent permitted delivery or application access. Non-production does not receive production credentials or customer data by default.

## 3. Choose the operating model

!!! note "Definition: Managed Kubernetes"

    Managed Kubernetes is a service in which a provider operates specified parts of the Kubernetes platform. The exact responsibilities depend on the service.


A provider can operate the control plane. That does not remove all customer responsibilities. Application teams still own their code, configuration and application behavior. The platform team still needs to manage the agreed cluster policies, access and workload operations.

| Responsibility | Example owner |
|---|---|
| Control plane availability and upgrades | Provider or internal platform team, according to contract |
| Node pools, networking and policies | Platform team and provider, according to contract |
| Application manifests, health checks and SLO | Application team |
| Database backup and restore | Data service owner |
| Incident coordination | Agreed incident owner |

Write a responsibility matrix before production launch. Confirm who receives alerts and who has permission to make changes. A managed service does not automatically make an application reliable.

## 4. Design the software delivery process

!!! note "Definition: Continuous Integration (CI)"

    CI builds and tests changes frequently. It provides feedback before a release.

!!! note "Definition: Continuous Delivery (CD)"

    Continuous delivery prepares tested changes for controlled release.

!!! note "Definition: GitOps"

    GitOps uses versioned desired configuration and a reconciliation process to keep a target environment aligned with that configuration.

!!! note "Definition: Image digest"

    An image digest identifies particular image content. It is more precise than a mutable tag.


The Order Service team changes Python code. CI tests the code, builds an image and publishes it to a registry. A separate configuration change selects that image for an environment.

A deployment controller reads the approved configuration and reconciles the cluster. A production release requires the approvals and policy checks defined by the company.

```mermaid
flowchart TD
    Git[Application Git repository] --> CI[CI: test and build]
    CI --> Registry[Approved image registry]
    CI --> Config[Deployment configuration Git]
    Config --> Approval[Review and approval]
    Approval --> CD[Deployment controller]
    CD --> API[Kubernetes API]
    Registry --> Pods[Order Pods]
    API -. desired state .-> Pods
```

The arrows show delivery and configuration flow, not ordinary HTTP requests. The registry supplies image content when needed. The Kubernetes API manages the required state.

GitOps does not automatically make every Git change safe. Limit who can approve production changes. Validate configuration and image provenance. Record the deployed revision. Avoid conflicting systems that continuously write different desired states.

!!! note "Definition: Progressive delivery"

    Progressive delivery introduces a change in stages and uses observed results to decide whether to continue.

!!! note "Definition: Canary release"

    A canary release sends a small portion of traffic to a new version before a wider release.


A basic Deployment rolling update can replace Pods in stages. It does not by itself provide precise percentage-based HTTP traffic control. A canary release needs suitable routing and measurement. Database schema changes must remain compatible with both versions during the transition.

## 5. Design network and identity boundaries

!!! note "Definition: Workload identity"

    Workload identity identifies an application process to another system. It can use short-lived credentials instead of long-lived shared secrets.

!!! note "Definition: Admission policy"

    An admission policy checks or changes API requests before Kubernetes stores accepted objects.

!!! note "Definition: ResourceQuota"

    A ResourceQuota limits aggregate resource consumption or object counts in a namespace.


Give each team permissions only for its duties. A developer who can deploy to a test namespace does not need cluster-wide administrative access.

The Order Service needs access to a database. Provide a dedicated identity with limited database permissions. Network restrictions alone do not authenticate the application. Identity permissions alone do not limit all network paths.

Use admission controls to enforce agreed requirements, such as permitted image sources and workload security rules. Use quotas to reduce the risk that one namespace consumes all shared resources. These controls must be tested.

```mermaid
flowchart LR
    Client --> Gateway[Public gateway]
    Gateway --> Order[Order Service]
    Order --> DB[(Database)]
    Identity[Identity provider] -. Identity .-> Order
    Policy[Admission and API policy] -. Policy .-> Order
```

The solid arrows show application communication. The dotted arrows show logical security relationships. This is a conceptual view, not a complete network configuration. TLS protects appropriate network connections. Authentication and authorization remain necessary.

## 6. Decide where data should live

The Order Service Pods can be replaced. Order data cannot be discarded.

A StatefulSet can provide stable Pod identities and storage claims. It does not provide database replication or application-consistent backup on its own.

| Option | Benefit | Questions to answer |
|---|---|---|
| Database inside Kubernetes | Shared deployment platform and infrastructure control | Who manages replication, backups, upgrades and failover? |
| External managed database | Provider can handle specified data operations | What are the cost, network, recovery and access limits? |

For this example, choose a managed database if it meets the RTO, RPO, latency and security requirements. This can reduce the platform team's work. Verify the provider's recovery behavior with a test.

!!! note "Definition: Disaster recovery (DR)"

    Disaster recovery is the planned restoration of service and data after a major disruption.

!!! note "Definition: Restore test"

    A restore test uses a backup or recovery process to verify that the required data and service can be recovered.


Keep different recovery assets for different needs:

- Git holds versioned application and infrastructure configuration.
- etcd backups can hold Kubernetes API state where the operating model permits.
- Database backups and replication protect order data.
- The image registry must retain the approved application images.
- The recovery process must restore identities and necessary secrets safely.

An etcd snapshot does not contain the contents of an external Order database. A volume snapshot may not guarantee application consistency. Test the actual restore path.

## 7. Plan for infrastructure failure

!!! note "Definition: Multi-zone architecture"

    A multi-zone architecture distributes resources across separate availability zones within a region.

!!! note "Definition: Multi-region architecture"

    A multi-region architecture uses resources in more than one geographic region.


A multi-zone design can reduce exposure to a zone failure. It does not protect against every regional failure. Multi-region delivery adds data consistency, routing, cost and operational complexity.

For the fictional Order Service, start with a multi-zone production cluster and a database with a suitable recovery design. Add a second region only if requirements justify it.

Consider these failures:

| Failure | Expected effect | Design and test |
|---|---|---|
| One Node fails | Some Pods disappear | Spread replicas and verify recovery |
| One zone fails | Many resources can disappear | Check remaining capacity, database and routing |
| Registry becomes unavailable | New image pulls can fail | Retain approved images and test recovery |
| API server becomes unavailable | Management changes can stop | Existing applications may continue; verify recovery |
| Database loses data | Orders can disappear | Restore data and measure RPO |
| Bad release | Customer errors increase | Test rollback and compatibility |

Do not assume that new Pods can start during a control plane outage. Existing Pods may continue to run, but recovery and endpoint changes can be limited.

## 8. Write an actual architecture decision

Here is a short ADR for the reference system.

**Context:** Ten teams need independent releases. Production and test have different access requirements. The Order Service has explicit availability and recovery objectives.

**Options:** One shared cluster; separate environments; dedicated clusters for each team.

**Decision:** Use separate production and non-production clusters. Add dedicated isolation for incompatible trust levels. Prefer a managed control plane and evaluate a managed database.

**Consequences:** More than one cluster needs upgrades and monitoring. Shared production infrastructure still has a shared failure risk. Teams must agree on delivery and support responsibilities.

**Verification:** Run a zone-failure test, a restore test and a failed-release recovery test in approved environments. Measure actual service behavior against the SLO, RTO and RPO.

**Open risks:** Database connection limits, cross-zone cost, provider dependencies, upgrade compatibility and recovery time remain to be tested.

A good ADR states how to know whether the decision worked. Do not declare the design successful only because the cluster starts.

## 9. Check your understanding

??? question "When would you prefer a dedicated cluster to a namespace?"

    When trust boundaries or failure risks require stronger separation than shared cluster controls provide. Consider the added infrastructure and operations cost.

??? question "The database backup is 30 minutes old. Does it meet a 15-minute RPO?"

    Not by itself. If no other recovery mechanism preserves newer data, the backup cannot meet the target.

??? question "Does a managed control plane remove the need for an on-call process?"

    No. Application and platform failures still need ownership, monitoring and recovery procedures.

??? question "Which measurement can show an architecture improvement?"

    A measurement that matches the requirement. For example, compare recovery time before and after the change while checking availability and cost.

You complete this level when you can design an alternative architecture, explain the trade-offs and write a testable ADR. A written exercise is not evidence of years of production experience.

[Architecture exercise](practice.md) · [Interview questions](interview.md) · [Quiz](quiz.md) · [Reference overview](../../knowledge.md)

## Sources

Primary references accessed 2026-12-08. All scenarios and numerical values are illustrative. No production operation was performed.

- [Production environments](https://kubernetes.io/docs/setup/production-environment/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
- [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Operating etcd](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Topology spread](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
