# Workloads

Pods sind die Ausführungseinheit. Deployment/ReplicaSet steuern austauschbare Replikate; StatefulSets unterstützen stabile Identitäten und geordnete Abläufe; Jobs bilden endliche Arbeit ab. Eine persistente Datenbank braucht dennoch Backup und anwendungsspezifische Replikation.

## Lernstatus

Übersicht vorhanden; eigene Levels 1–5 sind geplant. Die zugehörigen Grundlagen, Praxis und Prüfung befinden sich im [Kubernetes-Referenzkapitel](../index.md).

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
