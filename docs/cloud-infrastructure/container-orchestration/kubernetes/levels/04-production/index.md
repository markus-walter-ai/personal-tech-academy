# Kubernetes – Level 4: Production

## Messbare Lernziele
- Störungen anhand von Events, Logs, Status, Netzwerk und Metriken eingrenzen.
- Rollout-Risiko, Ressourcen und Autoscaling zusammen betrachten.
- Sicherheits- und Verfügbarkeitsmaßnahmen mit Grenzen erklären.

## Voraussetzungen
Level 3 und Erfahrung mit dem Wegwerfcluster. Produktive Handlungen nur nach Freigabe und Runbook.

## Theorie und Ablauf
Beginne mit Nutzerwirkung und SLO, nicht mit einem zufälligen Neustart. Prüfe jüngste Änderungen, Deployment-Status, Pod Conditions, Events, Logs und Service-Endpunkte. Vergleiche Fehlerquote, Latenz, Traffic und Sättigung mit Baseline. Trenne Mitigation (Dienst wiederherstellen) von Root Cause Analysis.

| Beobachtung | Hypothese | Evidenz |
|---|---|---|
| Pending | Kapazität, Affinity, Taints | describe pod, Scheduler Events |
| ImagePullBackOff | Image/Registry | Events, referenzierter Digest |
| CrashLoopBackOff | Startfehler, OOM, Probe | logs --previous, lastState |
| Running, nicht Ready | Readiness, Abhängigkeit | Conditions, Probes, Logs |
| 503 | keine nutzbaren Backends oder Proxyfehler | EndpointSlices, Gateway Logs |

```mermaid
flowchart TD
    E[Nutzerfehler oder SLO Alarm] --> R{Rollout kürzlich}
    R -->|Ja| D[Revision und Events prüfen]
    R -->|Nein| M[Metriken und Abhängigkeiten prüfen]
    D --> P[Pod Status und Logs]
    M --> P
    P --> S[Service und EndpointSlices]
    S --> V[Mitigation plus SLO verifizieren]
    V --> RCA[Root Cause Analysis]
```

## Verfügbarkeit und Kapazität
HPA verändert die Replikatanzahl anhand konfigurierter Metriken; CPU-Auslastung wird relativ zum Request berechnet. Metrics Server oder andere passende Metrik-APIs müssen vorhanden sein. HPA schafft keine neuen Nodes. PDB begrenzt bestimmte freiwillige Evictions, nicht jeden Ausfall und nicht beliebiges Löschen. Verteile Replikate über Failure Domains; plane ausreichende Kapazität für Rollouts. Liveness darf keine anfällige externe Abhängigkeit unnötig zum Restart-Auslöser machen.

## Security und Trade-offs
RBAC begrenzt API-Zugriffe; NetworkPolicy begrenzt unterstützte Datenpfade und benötigt eine durchsetzende Netzwerkimplementierung. Least privilege, Secret Rotation, Image-Digests und Admission-Policies gehören in die Plattform. Namespaces allein sind keine harte Isolation.

## Definition of Done
Zwei Störungen systematisch diagnostizieren, Mitigation und Verifikation dokumentieren, HPA/PDB-Grenzen erklären.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Debugging](https://kubernetes.io/docs/tasks/debug/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
