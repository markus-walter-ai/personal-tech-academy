# Exercises

## Investigate HTTP 503 after a rollout

**Time:** 40 minutes

**Goal:** Select a mitigation based on evidence.

**Setup:** Fictional incident; no production access

1. HTTP 503 increases from 0.1% to 20% after a release. The Pods are Running but none are Ready.
2. Write a diagnostic sequence with kubectl commands and expected evidence.
3. Propose a mitigation, verification and root cause analysis.

**Success criteria**

- Check readiness and EndpointSlices.
- Recommend rollback only if evidence supports it.
- Verify customer impact after mitigation.

**Hint:** Running does not mean Ready.

[Read the solution after your attempt](solutions/exercise-1.md).

## Calculate capacity and a disruption budget

**Time:** 25 minutes

**Goal:** Evaluate scaling and maintenance capacity.

**Setup:** Paper; simplified calculation

1. Six Pods request 200m CPU each and use 150m each. The HPA target is 50%. Calculate the desired replica count.
2. Check the Node capacity and one extra Pod for maxSurge: 1.
3. Explain the limits of a PDB with minAvailable: 4.

**Success criteria**

- Calculate nine desired replicas.
- Evaluate Node capacity separately.
- Explain that a PDB does not prevent every failure.

**Hint:** desired = ceil(current replicas * current utilization / target utilization)

[Read the solution after your attempt](solutions/exercise-2.md).
