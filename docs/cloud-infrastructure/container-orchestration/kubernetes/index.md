# Kubernetes

## Start hier – Kubernetes von Grund auf lernen

Wenn du Kubernetes noch nicht sicher erklären kannst, beginne nicht mit der Komponentenübersicht. Lerne anhand einer Python-Bestell-API zuerst, warum wir überhaupt mehrere Instanzen und Orchestrierung benötigen. Danach bauen wir die Architektur Schritt für Schritt auf.

**[Kurs starten: Level 1, Einheit 1 →](levels/01-awareness/units/01-one-server.md)**

- [Level 1 – Geführter Einstieg](levels/01-awareness/index.md): 6 Einheiten, ca. 105 min + 35 min Abschluss.
- [Level 2 – Architektur verstehen](levels/02-understanding/index.md): 9 Einheiten, ca. 195 min + 50 min Abschluss.
- [Level 3 – Implementieren](levels/03-implementation/index.md): bestehendes Praxislevel; noch nicht auf das neue Kursformat umgestellt.

Keine Installation für Level 1 und 2. Die folgende Übersicht ist zum Nachschlagen gedacht, nicht als Einstieg vorausgesetzt.

## Kurzüberblick

Kubernetes (K8s) verwaltet containerisierte Anwendungen auf einem Cluster. Statt einzelne Container manuell zu starten, definierst du den gewünschten Zustand über eine API. Controller versuchen laufend, den beobachteten Zustand daran anzunähern.

**Referenzkapitel:** fünf kumulative Lerntiefen, Praxis und Prüfungsfragen mit separaten Lösungen. Level 3 ist ein sinnvoller Einstieg in selbstständige Anwendungsbereitstellung; Level 4/5 behandeln Betrieb und Architektur. Die Inhalte sind ein Review-Entwurf, kein Nachweis erworbener Kompetenz.

## Motivation und Einordnung

Ein Unternehmen betreibt beispielsweise eine Bestell-API mit mehreren Replikaten. Deployments, Service Discovery, Rollouts und Ressourcenregeln reduzieren manuellen Betriebsaufwand. Kubernetes löst nicht automatisch Datenbankkonsistenz, Fehler im Anwendungscode, Sicherheit oder eine sinnvolle Service-Aufteilung. Kleine Anwendungen sind oft auf einer VM oder einem Managed Container Service einfacher zu betreiben.

## Architektur und Zusammenhänge

```mermaid
flowchart TD
    Git[Git und CI/CD] --> API[Kubernetes API]
    API --- ETCD[(etcd)]
    C[Controller] <--> API
    S[Scheduler] <--> API
    API <--> K[kubelet]
    K --> R[Container Runtime]
    R --> P[Pods]
    Client[Client] --> Service[Service]
    Service --> P
```

Der Steuerungspfad und der Datenpfad sind verschieden: API-Requests verändern Clusterobjekte; fachliche HTTP-Requests erreichen Workloads über Netzwerkkomponenten.

## Voraussetzungen

Container- und Netzwerkgrundlagen ab Level 2. Ab Level 3: YAML, Shell, Git und grundlegendes Linux-Verständnis (noch keine eigenen Academy-Nodes). Übungen verwenden einen Wegwerfcluster, niemals einen produktiven Cluster.

## Unterthemen

- [Workloads](workloads/index.md): Pod, Deployment, StatefulSet, Job.
- [Cluster Networking](cluster-networking/index.md): Service, DNS, NetworkPolicy.
- [Production Operations](operations/index.md): Rollout, Observability, Störungen.
- [Security](security/index.md): RBAC, Isolation und Workload Identity.

Unterthemen sind zunächst fachliche Übersichten; die vollständigen Lernstufen befinden sich hier im Hauptkapitel. Die Navigation wird aus den Topic-Metadaten erzeugt.

## Lernpfad

| Level | Nachweis | Richtwert inkl. Praxis |
|---|---|---:|
| 1 Awareness | Nutzen und Grenzen erklären | 2 h 20 min |
| 2 Understanding | API, Scheduler, Controller, Netzwerkfluss erklären | 4 h 5 min |
| 3 Implementation | Deployment, Service, Skalierung und Rollout im Lab | 3–4 h |
| 4 Production | Fehler anhand von Evidenz analysieren und beheben | 3–5 h |
| 5 Expertise | Plattform-ADR und Ausfallkonzept begründen | 2–3 h |

## Alternativen und verwandte Themen

Docker/Podman führen Container aus; Kubernetes orchestriert Workloads. Managed Container Services abstrahieren mehr Infrastruktur. Helm und GitOps können Deployment-Prozesse unterstützen, ersetzen aber nicht die Kubernetes API. [IAM](../../../security/iam/index.md) liefert den allgemeinen Identitäts- und Zugriffskontext.

[Generischer Lernplan und Golden Sample](reference-guide.md).

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Concepts](https://kubernetes.io/docs/concepts/)
- [Cluster Architecture](https://kubernetes.io/docs/concepts/architecture/)
- [kind Quick Start](https://kind.sigs.k8s.io/docs/user/quick-start)
