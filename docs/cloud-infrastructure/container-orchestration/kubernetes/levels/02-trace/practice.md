# Exercises

## Draw the reconciliation flow

**Time:** 30 minutes

**Goal:** Explain the management and application paths.

**Setup:** Paper or Mermaid

1. Draw the creation of a Deployment with two replicas.
2. Mark the storage of API data, Node assignment, container startup and status updates.
3. Draw the HTTP path separately.

**Success criteria**

- Correct roles for the API server, controllers, scheduler and kubelet.
- Application HTTP traffic does not pass through etcd.

**Hint:** Controllers create objects. The scheduler assigns Pods.

[Read the solution after your attempt](solutions/exercise-1.md).
