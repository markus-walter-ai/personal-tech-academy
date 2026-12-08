# Cluster Networking

Services bieten einen stabilen Zugriffspunkt auf wechselnde Endpunkte. DNS dient der Namensauflösung. Das CNI-Netzwerk und die Service-Datenebene realisieren die Kommunikation. NetworkPolicy ist nur wirksam, wenn die Netzwerkimplementierung sie unterstützt.

## Lernstatus

Übersicht vorhanden; eigene Levels 1–5 sind geplant. Die zugehörigen Grundlagen, Praxis und Prüfung befinden sich im [Kubernetes-Referenzkapitel](../index.md).

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
