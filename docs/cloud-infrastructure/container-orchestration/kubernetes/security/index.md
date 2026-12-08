# Kubernetes Security

RBAC kontrolliert API-Berechtigungen; NetworkPolicy kontrolliert unterstützten Netzwerkverkehr. Workload-Identitäten, Secret-Verwaltung, Admission und Isolation müssen separat entworfen werden. Namespaces allein bilden keine harte Mandantengrenze.

## Lernstatus

Übersicht vorhanden; eigene Levels 1–5 sind geplant. Die zugehörigen Grundlagen, Praxis und Prüfung befinden sich im [Kubernetes-Referenzkapitel](../index.md).

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
