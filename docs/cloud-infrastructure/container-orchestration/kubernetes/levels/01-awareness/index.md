# Kubernetes – Level 1: Awareness

## Messbare Lernziele
- In zwei Minuten erklären, warum Orchestrierung existiert.
- Cluster, Node, Pod, Deployment und Service unterscheiden.
- Entscheiden, wann Kubernetes unnötig komplex ist.

## Voraussetzungen
Allgemeines Softwareverständnis; keine Installation nötig.

## Theorie und Motivation
Ein einzelner Containerprozess ist leicht zu starten. Bei mehreren Replikaten und Rechnern entstehen Entscheidungen über Platzierung, Neustart, Netzwerk und Änderungen. Kubernetes abstrahiert diese Koordination. Du beschreibst einen Sollzustand und das System überwacht die tatsächliche Ausführung.

| Begriff | Aufgabe |
|---|---|
| Cluster | Verbund aus Steuerung und Workern |
| Node | Rechner, auf dem Workloads laufen |
| Pod | Kleinste planbare Ausführungseinheit; ein oder mehrere Container |
| Deployment | Verwaltet austauschbare Replikate und Rollouts |
| Service | Stabile Erreichbarkeit trotz wechselnder Pods |

## Architektur
```mermaid
flowchart LR
    Client --> Service
    Service --> P1[Pod 1]
    Service --> P2[Pod 2]
    D[Deployment] -. Sollzustand .-> P1
    D -. Sollzustand .-> P2
```

Die gestrichelten Pfeile beschreiben die Steuerungsbeziehung, nicht den HTTP-Datenpfad.

## Beispiel und Trade-offs
Eine Bestell-API benötigt drei Replikate. Bei Pod-Ausfall versucht der Controller Ersatz zu schaffen. Der Service-Name bleibt stabil. Das garantiert aber weder sofortige Wiederherstellung noch fehlerfreie Requests. Für eine kleine statische Website reicht beispielsweise statisches Hosting; ein Kubernetes-Cluster wäre unnötig.

## Fehlerbilder
Eine Anwendung mit einem Programmierfehler kann auch in Kubernetes ausfallen. Neustarts und Skalierung ersetzen weder Debugging noch Datenkonsistenz.

## Definition of Done
Begriffe ohne Nachlesen erklären und zwei Einsatzfälle sowie einen Nicht-Einsatzfall begründen.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Concepts](https://kubernetes.io/docs/concepts/)
- [Components](https://kubernetes.io/docs/concepts/overview/components/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
