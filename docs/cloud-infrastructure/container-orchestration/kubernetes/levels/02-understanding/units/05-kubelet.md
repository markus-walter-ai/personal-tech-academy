# kubelet und Runtime: Wie der Container startet

**Unit-ID:** kubernetes-l2-05-kubelet · **Zeit:** 20 min

[← Scheduler: Auf welchem Rechner läuft der Pod?](04-scheduler.md) · [Kursübersicht](../index.md) · [Deployment, StatefulSet, Job und DaemonSet →](06-workload-types.md)

## Lernziel und Vorwissen

Erkläre Start, Statusmeldung und Unterschied zwischen Container-Neustart und Ersatz-Pod.

Vorwissen: [Scheduler: Auf welchem Rechner läuft der Pod?](04-scheduler.md).

## Ausgangssituation

Der Scheduler hat Node B ausgewählt. Wer holt das Image, startet Python und meldet das Ergebnis?

## Ein Agent auf dem Worker

Der **kubelet** ist der Node-Agent, der für die Ausführung der auf seinem Node zugewiesenen Pods sorgt. Er beobachtet deren Spezifikationen über die API und steuert eine Container Runtime, beispielsweise containerd. Die Runtime verwaltet u. a. Image-Download und Containerprozesse.

```mermaid
sequenceDiagram
    participant A as API Server
    participant K as kubelet Node B
    participant R as Container Runtime
    participant I as Registry
    K->>A: Zugewiesene Pods beobachten
    K->>R: Pod Container vorbereiten
    R->>I: Image falls noetig holen
    R->>R: Prozess starten
    R-->>K: Laufzeitstatus
    K->>A: Pod Status melden
```

Die Pfeile zeigen einen vereinfachten Austausch. In echten Implementierungen kommen Netzwerk- und Speicher-Plugins hinzu. Der Scheduler wird nach der Bindung nicht zum Prozessmanager.

Wenn die Anwendung abstürzt, kann der kubelet einen Container innerhalb des vorhandenen Pods gemäß Restart Policy erneut starten. Geht dagegen der ganze Pod verloren und gehört zu einem ReplicaSet, kann dessen Controller ein neues Pod-Objekt erzeugen. Das neue Objekt besitzt eine eigene Identität; es kann auf einem anderen Node landen.

Ein fehlgeschlagener Image-Download kann zu ImagePullBackOff führen (wiederholte Pull-Versuche mit Wartezeit). Wiederholte Prozessabbrüche können CrashLoopBackOff hervorrufen. Beides sind beobachtbare Wartezustände, nicht die Ursache selbst.

## Status und Bereitschaft

Ein laufender Prozess ist nicht unbedingt bereit, Anfragen zu beantworten. Die genaue Gesundheitsprüfung folgt in Einheit 08.

## Typische Verständnisfragen

**Ist kubelet ein zentraler Dienst?**

Nein. Er läuft auf den Nodes, die Pods ausführen.

**Muss bei jedem Restart das Image erneut geladen werden?**

Nicht zwingend; Cache und Image Pull Policy beeinflussen das Verhalten.

**Kann ein Container restartet werden, ohne dass der Pod ersetzt wird?**

Ja. Das sind verschiedene Lebenszyklen.

## Mini-Übung und Selbstcheck

Ordne zwei Fälle zu: Python beendet sich mit Exit-Code 1; der komplette Node fällt dauerhaft aus.

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Beim Prozessabbruch kann der kubelet den Container gemäß Restart Policy neu starten. Beim Node-Ausfall kann nach Erkennung und den relevanten Regeln ein Ersatz-Pod durch den Workload-Controller angelegt und neu platziert werden. Kein sofortiger Ersatz garantiert.

</details>

## Merksatz und nächster Schritt

Erkläre Start, Statusmeldung und Unterschied zwischen Container-Neustart und Ersatz-Pod. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Deployment, StatefulSet, Job und DaemonSet.

[← Scheduler: Auf welchem Rechner läuft der Pod?](04-scheduler.md) · [Kursübersicht](../index.md) · [Deployment, StatefulSet, Job und DaemonSet →](06-workload-types.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview/components](https://kubernetes.io/docs/concepts/overview/components/)
- [Kubernetes: concepts/workloads/pods](https://kubernetes.io/docs/concepts/workloads/pods/)
- [Kubernetes: concepts/architecture](https://kubernetes.io/docs/concepts/architecture/)
