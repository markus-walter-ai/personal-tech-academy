# Kubernetes: Decide

## What you will decide

Level 2 showed how Kubernetes runs one application. This level decides how a company should run many of them. You choose the number of clusters, who operates them, where the data lives and how many locations to use. Each choice trades safety against cost and team effort. You finish with a short written decision that a reviewer can check.

!!! tip "Key idea"

    Start from measurable recovery and isolation targets, then pick the simplest platform that meets them.

## Overview

You decide in a fixed order. Each choice is measured against the targets from the first step.

```mermaid
flowchart TD
    T[1. Recovery targets] --> B[2. Cluster boundaries]
    B --> O[3. Who operates it]
    O --> D[4. Where data lives]
    D --> Z[5. Zones or regions]
    Z --> C[6. Path to production]
    class T authority
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
```

*In which order do you decide?* Targets come first, because every later choice is checked against them.

- **Recovery targets:** how long an outage and how much data loss the business accepts.
- **Cluster boundaries:** which teams and workloads may share a cluster.
- **Who operates it:** a cloud provider or your own platform team.
- **Where data lives:** inside the cluster or in a separate database service.
- **Zones or regions:** how many separate locations the platform uses.
- **Path to production:** how a code change becomes a running Pod.

**Your path through this lesson** (45 minutes, no installation needed)

1. Which targets drive the decision? (7 min)
2. One cluster or several? (8 min)
3. Managed or self-operated? (7 min)
4. Where should the order data live? (8 min)
5. One zone, several zones or several regions? (7 min)
6. How do changes reach production? (8 min)

You need [Level 2](../02-trace/index.md). **Example used in this lesson:** a fictional company with ten teams and 40 services. One team owns the Order Service, which stores orders in a database.

## Step 1: Which targets drive the decision?

!!! tip "Key idea"

    Write down how long an outage and how much data loss the business accepts, because these numbers decide everything else.

Teams often start with "we need three clusters in two regions". That is a solution without a problem. First agree on targets with the business owner. Then every later choice has a test: does it meet the targets, and at what cost?

!!! note "Definition: Recovery time objective (RTO)"

    The RTO is the longest time a service may be down after a major failure. **Example:** 60 minutes.

!!! note "Definition: Recovery point objective (RPO)"

    The RPO is the largest amount of data, measured in time, that you may lose. **Example:** 15 minutes of orders.

| Target for the Order Service | Value in this example |
|---|---|
| Availability | 99.9% of requests succeed over 30 days (a full outage may last at most 43 minutes) |
| RTO | 60 minutes |
| RPO | 15 minutes |
| Isolation | production separate from development |

*What must the platform achieve?* These four rows are the yardstick for steps 2 to 6.

Example: the database fails at 12:00. The 15-minute RPO means you must recover all orders up to at least 11:45. The 60-minute RTO means customers can order again by 13:00.

!!! warning "A target you never test is only a wish"

    Plan a restore test and a failure test for every target. Measure the real result.

??? question "Quick check: The database is backed up every 30 minutes. Does that meet a 15-minute RPO?"

    No. In the worst case you lose 30 minutes of orders. You need more frequent backups or continuous replication.

## Step 2: One cluster or several?

!!! tip "Key idea"

    A namespace only groups objects; workloads that must not share a failure or a trust level need separate clusters.

All 40 services could run in one cluster. Then every team shares one control plane. A bad cluster-wide change can stop all services at once. More clusters reduce how much breaks together, but each one needs upgrades, monitoring and capacity planning.

!!! note "Definition: Namespace"

    A namespace is a named group of objects inside one cluster. **Example:** the namespace `orders` holds the Order Service Deployment and Service.

!!! note "Definition: Trust boundary"

    A trust boundary separates workloads that have different security assumptions. **Example:** your own code and code uploaded by customers.

| Option | Benefit | Cost or risk |
|---|---|---|
| One shared cluster | least operations work | one failure or breach can affect all teams |
| Production and non-production clusters | test changes cannot break production | two clusters to upgrade and monitor |
| Extra dedicated clusters | strong separation for untrusted workloads | more cost, policy and upgrade work |

```mermaid
flowchart TD
    Teams[Ten teams] --> NP[Non-production cluster]
    Teams -->|approved release| P[Production cluster]
    U[Untrusted workloads] --> D[Dedicated cluster]
    class P service
    class U fail
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which workloads share a cluster?* Teams test in non-production and release to production. Untrusted code gets its own cluster.

Scenario: a team tests a new cluster-wide network rule. In one shared cluster, the rule also blocks the Order Service in production. With a separate non-production cluster, only test services break.

!!! warning "Namespaces do not isolate untrusted code"

    Pods in different namespaces share the same Nodes and control plane. Use a separate cluster for code you do not trust.

??? question "Quick check: Partner companies upload their own plug-in code to run on your platform. Namespace or cluster?"

    A dedicated cluster. The partner code is on the other side of a trust boundary, and a namespace alone does not isolate it.

## Step 3: Managed or self-operated?

!!! tip "Key idea"

    The provider runs the control plane, but your teams still own the applications, the data and incident response.

Running a control plane is real work. Someone must upgrade it, back up etcd and repair it at night. A cloud provider can do this part. The rest stays with you, so write down who owns what before the first production release.

!!! note "Definition: Managed Kubernetes"

    Managed Kubernetes is a cloud service in which the provider operates the control plane. The contract defines the exact split of duties.

| Responsibility | Usual owner with managed Kubernetes |
|---|---|
| Control plane availability and upgrades | provider |
| Nodes, network rules, access policies | platform team, partly provider |
| Manifests, probes, application errors | application team |
| Database backup and restore | data owner |

*Who is called when something breaks?* Only the first row moves to the provider.

Scenario: the provider upgrades the control plane. The new version no longer accepts an old API version that the Order Service manifest still uses. The next deployment fails. The provider did its job; the application team must fix the manifest.

??? question "Quick check: Does a managed control plane remove the need for an on-call team?"

    No. Application failures, bad releases and data problems still need an owner who responds.

## Step 4: Where should the order data live?

!!! tip "Key idea"

    Pods can be replaced but order data cannot, so its backup and restore need an owner and a tested procedure.

A StatefulSet gives Pods stable names and storage. It does not copy data to another location or create backups. You can run the database inside Kubernetes, but then your team owns replication, backups, upgrades and failover. A managed database service takes over part of that work.

!!! note "Definition: Restore test"

    A restore test loads a backup into a test environment. It measures how long recovery takes and what is missing.

| Backup | Contains | Does not contain |
|---|---|---|
| Git repository | manifests and configuration | running state, data |
| etcd snapshot | Kubernetes objects | orders in the database |
| Database backup | orders | Kubernetes objects |
| Image registry | application images | configuration |

*What does each backup bring back?* You need all four to rebuild the Order Service.

Scenario: the cluster is lost and you restore the etcd snapshot. The Deployment and Service come back. The Pods start, but the order list is empty. The orders were never in etcd; they need the database backup.

!!! warning "Choose the database by the targets"

    A managed database fits only if it meets the RTO, RPO and latency targets. Check this with a restore test, not with the product page.

??? question "Quick check: Why is an etcd backup alone not enough to recover the Order Service?"

    etcd holds only Kubernetes objects. The orders live in the database and need their own backup and restore test.

## Step 5: One zone, several zones or several regions?

!!! tip "Key idea"

    Use several zones to survive a data center loss; add a second region only when the targets require it.

!!! note "Definition: Region"

    A region is a geographic area in which a cloud provider runs several separate data centers. **Example:** Frankfurt.

!!! note "Definition: Availability zone"

    An availability zone is one or more data centers inside a region, with their own power and network.

If all Pods run in one zone, one power failure stops the service. Spreading across zones protects against that, but you must keep spare capacity. A second region protects against a regional outage. It makes data copies, routing and cost much harder.

| Failure | Effect without a design | Design answer |
|---|---|---|
| One Node fails | some Pods stop | several replicas on different Nodes |
| One zone fails | many Pods stop | Pods in two or more zones, with spare room |
| One region fails | everything stops | second region, only if the targets need it |

*Which failure does each design survive?* Each row costs more than the row above.

Example: the Order Service needs 4 Pods at peak load. You spread 4 Pods over 2 zones, 2 per zone. Zone A fails. Only 2 Pods remain, which is half the needed capacity. To survive a zone loss at peak, each zone needs room for 4 Pods: 8 in total.

??? question "Quick check: The Order Service needs 6 Pods at peak and runs in 3 zones. How many Pods must each zone hold to survive one zone loss?"

    3. Two remaining zones must carry 6 Pods together, so each zone needs 3, which is 9 in total.

## Step 6: How do changes reach production?

!!! tip "Key idea"

    Every production change goes through Git, review and a controller, so you know what runs and can return.

With ten teams, people must not change production by hand. Instead, the desired configuration lives in Git. A reviewed change in Git is the only way to change production. A controller in the cluster applies it, like the controllers from Level 2.

!!! note "Definition: GitOps"

    GitOps keeps the desired configuration in Git. A controller compares the cluster with Git and applies every difference.

!!! note "Definition: Image digest"

    An image digest is a checksum that names exactly one image content. A tag such as `1.4` can later point to different content.

```mermaid
flowchart TD
    A[Code repository] --> CI[Test and build]
    CI --> R[Image registry]
    CI --> G[Config repository]
    G --> V[Review and approval]
    V --> C[GitOps controller]
    C --> K[Production cluster]
    class V authority
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
```

*How does a code change reach production?* The build publishes an image. A reviewed configuration change selects it, and the controller applies it.

```yaml title="YAML: production configuration with an image digest (excerpt)"
# config repository: production/order-service.yaml (excerpt)
containers:
  - name: order-service
    image: registry.example.com/order-service@sha256:4f1c9a...
```

The digest makes the release repeatable. A rollback is a Git revert to the previous digest.

??? question "Quick check: Why reference a digest instead of the tag `1.4` in production?"

    Someone can push different content under the same tag. A digest always names the same image.

## Putting it together

The decision guide gives a starting choice for each question. Change the choice only when a target or constraint requires it.

| Question | Starting choice | Change it when |
|---|---|---|
| Cluster boundaries | production and non-production clusters | untrusted code needs a dedicated cluster |
| Operations | managed control plane | rules require your own data centers |
| Data | managed database | it fails the RTO or RPO restore test |
| Locations | one region, three zones | the targets require surviving a regional outage |
| Delivery | GitOps with image digests | never skip the review |

*Which option is the default, and what changes it?* Each row ties a choice to a target from step 1.

**Example decision record (ADR).** An architecture decision record documents one important decision.

- **Context:** ten teams need independent releases. The Order Service needs RTO 60 minutes and RPO 15 minutes.
- **Options:** one shared cluster; production and non-production clusters; one cluster per team.
- **Decision:** production and non-production clusters, managed, in three zones of one region. Orders live in a managed database.
- **Consequences:** two clusters to upgrade. A regional outage is not covered.
- **Verification:** a zone-failure test, a restore test and a failed-release test. Each result is measured against the targets.

**You can now:**

- turn business needs into an RTO, an RPO and an isolation target
- justify one cluster, several clusters or a dedicated cluster
- state what a managed service does and does not take over
- list which backup restores what
- write a short ADR that a reviewer can test

## With operations experience

This optional part uses [Level 5](../05-operate/index.md). Operations add three inputs to the decision. First, each extra cluster adds upgrade and monitoring work every few months. Second, real outages often come from bad releases and configuration, not lost zones. Third, spare zone capacity has a monthly cost. Compare your first decision with these numbers after a few months.

## Check your understanding

??? question "1. A team wants two regions 'to be safe'. What do you ask first?"

    Ask for the RTO and RPO. A second region is justified only if a regional outage would break those targets.

??? question "2. A payment team handles card data under strict rules. The other nine teams do not. What do you choose?"

    A dedicated cluster for the payment team. It sits behind a different trust boundary. The other teams can share the production cluster.

??? question "3. Spot the mistake: 'We use managed Kubernetes, so we do not need a restore plan for the orders.'"

    The provider runs the control plane only. The data owner still needs a database backup and a tested restore.

??? question "4. Predict: you restore only the etcd snapshot after losing a cluster. What do customers see?"

    The Order Service starts again, but the orders are missing. The database must be restored separately.

??? question "5. The Order Service runs 4 Pods in 2 zones and needs all 4 at peak. One zone fails at peak. What happens?"

    Only 2 Pods remain, so the service is overloaded. Each zone needs room for 4 Pods to survive this.

??? question "6. Spot the mistake: an engineer runs `kubectl apply` on production with the image `order-service:latest`."

    The change bypasses Git and review, so nobody can trace it. The tag `latest` can change, so the release is not repeatable. Use GitOps and a digest.

??? question "7. Which measurement can show that a new architecture is better?"

    One that matches a target, measured before and after. For example, the time of a restore test compared with the RTO, together with the cost.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Hands-on path: [Build](../04-build/index.md), then [Operate](../05-operate/index.md).
- Reference: [Kubernetes knowledge overview](../../knowledge.md)

## Sources

Checked 2026-12-12. Official Kubernetes documentation. All targets and numbers are teaching values; no production test was run.

- [Production environment](https://kubernetes.io/docs/setup/production-environment/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
- [Namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)
- [Operating etcd clusters](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Running in multiple zones](https://kubernetes.io/docs/setup/best-practices/multiple-zones/)
- [Deprecated API migration guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [Images and digests](https://kubernetes.io/docs/concepts/containers/images/)
