# Kubernetes security

Applications need only the permissions and network access necessary for their tasks. Kubernetes provides several controls. Each control solves a different problem.

!!! note "Definition: RBAC"

    Role-Based Access Control (RBAC) controls permissions to use the Kubernetes API through roles and bindings.

!!! note "Definition: NetworkPolicy"

    A NetworkPolicy controls selected connections to or from Pods. It requires a network implementation that supports the policy.

!!! note "Definition: ServiceAccount"

    A ServiceAccount provides an identity for processes that run in Pods and need to access the Kubernetes API.

The Order Service does not need cluster administration rights. Give it only the access it needs. Restrict its network access to required destinations. Use a separate mechanism to authorize access to the application database.

```mermaid
flowchart TD
    I[Identity] -->|API permissions| A[Kubernetes API]
    P[Order Pod] -->|Allowed network connection| D[(Database)]
    N[Network policy] -. Restricts network .-> P
```

The top arrow shows management access. The lower path shows application access. A namespace separates object names. It does not create a complete security boundary.

Read [Level 4](../levels/04-production/index.md) for operational controls and [Level 5](../levels/05-expertise/index.md) for trust boundaries.

This subtopic is an overview. Its separate five-level curriculum is not yet available.

Sources: [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/), [Service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/), [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) and [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/), accessed 2026-12-08.
