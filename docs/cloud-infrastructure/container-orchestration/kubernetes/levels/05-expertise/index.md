# Kubernetes – Level 5: Expertise

## Messbare Lernziele
- Eine Enterprise-Plattform anhand von Anforderungen und Alternativen entwerfen.
- Mandantengrenzen, Failure Domains, RTO/RPO und Ownership konkret begründen.
- Architekturentscheidungen mit Messgrößen und Exit-Kriterien dokumentieren.

## Voraussetzungen
Levels 1–4, Erfahrungen aus verteilten Systemen. Eine Designübung ist kein Nachweis langjähriger Betriebserfahrung.

## Theorie und Architektur
Eine Plattform ist mehr als ein Cluster. Trenne Developer Experience, Delivery, Runtime, Identity, Observability und Operations. Ein Managed Kubernetes kann Control-Plane-Aufgaben übernehmen; die Verantwortung für Workloads, IAM, Daten und SLOs bleibt geteilt. Ein gemeinsamer Cluster reduziert Overhead, erhöht aber mögliche gemeinsame Ausfall- und Sicherheitswirkungen. Isolierte Cluster können Trust Boundaries und Blast Radius verkleinern, erhöhen jedoch Kosten und Betriebsaufwand.

```mermaid
flowchart TD
    Dev[Team Repositories] --> CI[CI Test Scan Sign]
    CI --> Reg[Image Registry]
    CI --> Git[Deployment Config Git]
    Git --> CD[Deployment Controller]
    Reg --> Prod[Production Cluster]
    CD --> Prod
    ID[Identity und Policy] --> Prod
    Prod --> Obs[Observability und On-call]
    Prod --> DB[(Daten und Backup)]
```

Diagramm als konzeptionelles Zielbild, keine installierbare Plattform. GitOps verwaltet deklarativen Deployment-Zustand; ein CI-Ergebnis allein ist keine Produktionsfreigabe. Plattformregeln sollten minimale Rechte, standardisierte Deployment-Pfade, nachvollziehbare Änderungen, Rollback und kontrollierte Ausnahmen bieten.

## Trade-offs
| Entscheidung | Kriterien |
|---|---|
| Shared vs. dedicated clusters | Mandantenvertrauen, regulatorische Grenzen, Blast Radius, Kosten |
| Managed vs. self-managed | Verantwortung, Expertise, Upgrade-Fenster, Anbieterbindung |
| Stateful in cluster vs. managed database | Backup/Restore, RPO/RTO, Latenz, Kosten, Betrieb |
| Rolling vs. progressive delivery | Änderungsrisiko, Telemetrie, Traffic-Steuerung |
| Multi-zone vs. multi-region | Ausfallannahmen, Datenkonsistenz, Kosten, Wiederanlauf |

## Failure Scenarios
Zone-Ausfall: Replikatverteilung, freie Kapazität und Datenreplikation prüfen. Registry-Ausfall: laufende Pods können weiterlaufen, neue Starts hängen von Image-Cache und Pull-Policy ab. Control-Plane-Ausfall: vorhandene Workloads können weiterlaufen, Änderungen und Recovery können eingeschränkt sein. Backups nur dann als wirksam betrachten, wenn Restore getestet ist. etcd-Backup ersetzt keine Anwendungsdaten-Sicherung.

## Definition of Done
Eine nachvollziehbare ADR mit Alternativen, Sicherheitsgrenzen, SLO/RTO/RPO, Ownership, Tests und offenen Risiken erstellen.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Cluster Architecture](https://kubernetes.io/docs/concepts/architecture/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Container Images](https://kubernetes.io/docs/concepts/containers/images/)
