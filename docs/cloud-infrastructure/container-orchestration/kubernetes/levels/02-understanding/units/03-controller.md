# Controller: Wer erzeugt die gewünschten Pods?

**Unit-ID:** kubernetes-l2-03-controller · **Zeit:** 25 min

[← API Server und etcd: Wo lebt der Zustand?](02-api-server-etcd.md) · [Kursübersicht](../index.md) · [Scheduler: Auf welchem Rechner läuft der Pod? →](04-scheduler.md)

## Lernziel und Vorwissen

Verfolge Deployment → ReplicaSet → Pod und erkläre, warum mehrere Regelkreise nötig sind.

Vorwissen: [API Server und etcd: Wo lebt der Zustand?](02-api-server-etcd.md).

## Ausgangssituation

Ein API-Objekt enthält drei Replikate. Die Datenbank speichert es. Wie wird daraus eine tatsächliche Änderung?

## Regelkreis in kleinen Schritten

Der Controller beobachtet API-Objekte, vergleicht gewünschten und beobachteten Zustand und fordert Änderungen an. Beobachtung erfolgt typischerweise über API-Listen und Watches (Benachrichtigungen über Änderungen), ergänzt durch erneute Abgleiche. Er muss mit Verzögerung, Wiederholung und zwischenzeitlichen Fehlern umgehen.

Für unseren Order Service arbeitet eine Kette:
1. Der Deployment Controller verwaltet ein **ReplicaSet**: ein Objekt für eine gewünschte Anzahl passender Pods.
2. Der ReplicaSet Controller erzeugt oder entfernt Pod-Objekte, um die Anzahl anzugleichen.
3. Neue Pod-Objekte müssen anschließend platziert und ausgeführt werden.

```mermaid
flowchart TD
    D[Deployment 3 und Vorlage v1] -->|Deployment Controller| R[ReplicaSet 3]
    R -->|ReplicaSet Controller| P1[Pod Objekt A]
    R --> P2[Pod Objekt B]
    R --> P3[Pod Objekt C]
```

Die Pfeile stehen für Verwaltungsbeziehungen und API-Änderungen. Sie zeigen noch keine laufenden Prozesse. Ein ReplicaSet zählt passende Pods anhand von Auswahlregeln; diese werden mit Labels im Networking-Teil konkret.

Bei einem Versionswechsel kann das Deployment ein neues ReplicaSet aufbauen und das alte kontrolliert herunterfahren. So können während eines Rolling Updates alte und neue Pods zeitweise gleichzeitig existieren.

## Soll-Ist-Beispiel

Gewünscht: 3; beobachtet: 2 passende Pods. Der zuständige Regelkreis erzeugt einen neuen Pod-Datensatz. Wenn er erneut denselben Zustand beobachtet, muss er Änderungen so koordinieren, dass nicht unbegrenzt Duplikate entstehen. API-Zustand ist die Grundlage, nicht ein einmaliger Shell-Workflow.

## Typische Verständnisfragen

**Startet der Deployment Controller den Python-Prozess?**

Nein. Er verwaltet Objekte. kubelet und Runtime übernehmen später die Ausführung.

**Warum zwei Controller?**

Das Deployment steuert Revisions- und Rollout-Verhalten; das ReplicaSet hält die gewünschte Anzahl passender Pods.

**Kann ich nur einen Pod definieren?**

Ja. Ohne passenden übergeordneten Controller wird aber kein neuer Ersatz-Pod als Replikat garantiert.

## Mini-Übung und Selbstcheck

Zeichne Deployment, ReplicaSet und drei Pod-Objekte. Streiche eines der Objekte. Wer legt den Ersatz an?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Der ReplicaSet Controller gleicht seine Sollanzahl ab und fordert über die API einen neuen Pod an. Die Deployment-Ebene verwaltet das ReplicaSet. Der neue Pod ist noch nicht zwangsläufig gestartet.

</details>

## Merksatz und nächster Schritt

Verfolge Deployment → ReplicaSet → Pod und erkläre, warum mehrere Regelkreise nötig sind. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Scheduler: Auf welchem Rechner läuft der Pod?.

[← API Server und etcd: Wo lebt der Zustand?](02-api-server-etcd.md) · [Kursübersicht](../index.md) · [Scheduler: Auf welchem Rechner läuft der Pod? →](04-scheduler.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/architecture/controller](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Kubernetes: concepts/workloads/controllers/deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Kubernetes: concepts/overview/working-with-objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
