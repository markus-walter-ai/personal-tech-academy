# API Server und etcd: Wo lebt der Zustand?

**Unit-ID:** kubernetes-l2-02-api-server-etcd · **Zeit:** 20 min

[← Wie wir dem Cluster einen Auftrag geben](01-api-object.md) · [Kursübersicht](../index.md) · [Controller: Wer erzeugt die gewünschten Pods? →](03-controller.md)

## Lernziel und Vorwissen

Erkläre die Rolle des API Servers und von etcd, ohne diese mit der Anwendungsdatenbank zu verwechseln.

Vorwissen: [Wie wir dem Cluster einen Auftrag geben](01-api-object.md).

## Ausgangssituation

Mehrere Clusterkomponenten müssen denselben Auftrag sehen. Wie verhindern wir, dass jede ihre eigene widersprüchliche Kopie der Wahrheit besitzt?

## Gemeinsamer Zustandszugriff

Der **API Server** (kube-apiserver) nimmt Kubernetes-API-Aufrufe entgegen. Vereinfacht prüft er, wer anfragt (**Authentifizierung**), ob die Aktion erlaubt ist (**Autorisierung**), und ob die Anfrage durch weitere Regeln zugelassen wird (**Admission**). Er validiert Objekte und stellt die API bereit.

**etcd** ist ein verteilter Key-Value Store, also eine Datenbank für Schlüssel und Werte, in der der API Server den Kubernetes-Objektzustand speichert. Andere normale Clusterkomponenten verwenden die API statt direkt auf etcd zuzugreifen.

```mermaid
flowchart LR
    K[kubectl] -->|API Aufruf| A[API Server]
    A <-->|API Zustand| E[(etcd)]
    C[Controller] <-->|API| A
    S[Scheduler] <-->|API| A
```

Pfeile zeigen den Zugriff auf API-Objekte, nicht Bestellverkehr. Controller (die Soll-Ist-Regelkreise aus Level 1) und Scheduler (die Komponente für die Platzierung von Pods) werden in den nächsten Einheiten einzeln untersucht. Der API Server koordiniert Zugriffe; er führt nicht die Python-Anwendung aus.

## Zwei völlig unterschiedliche Datenarten

Im etcd-Zustand steht z. B. dass order-service drei Replikate haben soll. Eine Bestellung mit der Nummer 42 gehört in die Anwendungsdatenbank, sobald echte Persistenz eingeführt wird. Ein etcd-Backup ersetzt daher kein Backup der Bestellungen.

Ein Ausfall des API-Zugriffs kann neue Änderungen und Wiederherstellung behindern, während bereits laufende Prozesse je nach Zustand weiterarbeiten. Das ist keine Garantie für störungsfreien Datenverkehr.

## Typische Verständnisfragen

**Ist der API Server der HTTP-Endpunkt unseres Order Service?**

Nein. Er dient zur Verwaltung des Clusters; die Anwendung hat ihre eigene HTTP-Schnittstelle.

**Warum ist etcd nicht einfach PostgreSQL für die App?**

Es speichert den Zustand der Kubernetes API. Anwendungsdaten und deren Lebenszyklus sind davon unabhängig.

**Muss ich etcd als Entwickler direkt administrieren?**

Normalerweise nicht. Die Plattform betreibt die Control Plane; Verantwortlichkeiten hängen vom Betriebsmodell ab.

## Mini-Übung und Selbstcheck

Ordne replicas: 3, Bestellung 42 und einen kubectl-API-Aufruf den richtigen Schichten zu.

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

replicas: 3 gehört zum API-Objektzustand, Bestellung 42 zur Anwendung bzw. ihrer Datenbank, kubectl spricht den API Server an.

</details>

## Merksatz und nächster Schritt

Erkläre die Rolle des API Servers und von etcd, ohne diese mit der Anwendungsdatenbank zu verwechseln. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Controller: Wer erzeugt die gewünschten Pods?.

[← Wie wir dem Cluster einen Auftrag geben](01-api-object.md) · [Kursübersicht](../index.md) · [Controller: Wer erzeugt die gewünschten Pods? →](03-controller.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview/components](https://kubernetes.io/docs/concepts/overview/components/)
- [Kubernetes: concepts/architecture](https://kubernetes.io/docs/concepts/architecture/)
