# Kubernetes – Level 2: Understanding

## Messbare Lernziele
- Reconciliation vom API-Request bis zum laufenden Pod erklären.
- Scheduling, kubelet und Runtime klar trennen.
- Datenpfad über DNS und Service sowie Workload-Arten einordnen.

## Voraussetzungen
Level 1, Container- und Networking-Grundlagen.

## Architektur und technische Abläufe

```mermaid
sequenceDiagram
    participant U as kubectl
    participant A as API Server
    participant E as etcd
    participant C as Controller
    participant S as Scheduler
    participant K as kubelet
    U->>A: apply Deployment
    A->>E: API Zustand persistieren
    C->>A: ReplicaSet und Pod Objekte abgleichen
    S->>A: Pod einem Node zuweisen
    K->>A: PodSpec beobachten
    K->>K: Container Runtime starten
    K->>A: Status berichten
```

Das Diagramm abstrahiert mehrere Watch- und Reconciliation-Schleifen. Der API Server prüft Authentifizierung, Autorisierung und Admission; etcd hält API-Zustand. Der Scheduler weist ungebundene Pods Nodes zu. Der kubelet startet und überwacht die zugewiesenen Workloads über die Runtime. Controller beobachten Objekte und gleichen Soll- und Istzustand ab. Reconciliation ist wiederholbar; ein einzelner erfolgreicher API-Request bedeutet nicht, dass die App bereits verfügbar ist.

## Workload- und Datenebene
Deployment für austauschbare langlebige Replikate, StatefulSet für Workloads mit stabiler Identität, Job für endliche Arbeit, DaemonSet für passende Nodes. Ein Namespace organisiert namespaced Ressourcen. Labels beschreiben Objekte; Selectors verbinden passende Objekte. Ein Service mit Selector wird über EndpointSlices mit Backends verknüpft.

```mermaid
flowchart LR
    A[Client Pod] --> DNS[Cluster DNS]
    DNS -. Service IP .-> A
    A --> S[Service Datenebene]
    S --> P1[Ready Pod A]
    S --> P2[Ready Pod B]
```

Service-IP und DNS bleiben normalerweise stabil, Pod-Adressen nicht. Die konkrete Weiterleitung hängt von der Netzwerkimplementierung ab. Ingress oder Gateway plus passende Implementierung kann externen HTTP-Verkehr vermitteln. PersistentVolume und PersistentVolumeClaim abstrahieren Speicher, nicht Datenbankreplikation.

## Trade-offs und Fehlerbilder
Pending kann auf nicht erfüllbare Scheduling-Bedingungen oder andere Startprobleme hinweisen; Events liefern Evidenz. Running heißt nicht Ready. Ein nicht passender Selector kann einen Service ohne verwendbare Backends hinterlassen.

## Definition of Done
Zeichne Steuerungs- und Datenpfad getrennt, ordne jede Komponente richtig zu und erkläre drei Workload-Typen.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Cluster Architecture](https://kubernetes.io/docs/concepts/architecture/)
- [Components](https://kubernetes.io/docs/concepts/overview/components/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
