# Production Operations

Betrieb bedeutet SLOs, Telemetrie, Ressourcen, Rollouts, Eskalation und Wiederherstellung. Readiness und Liveness haben verschiedene Aufgaben; HPA und Node-Kapazität müssen zusammenpassen.

## Lernstatus

Übersicht vorhanden; eigene Levels 1–5 sind geplant. Die zugehörigen Grundlagen, Praxis und Prüfung befinden sich im [Kubernetes-Referenzkapitel](../index.md).

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Debugging](https://kubernetes.io/docs/tasks/debug/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
