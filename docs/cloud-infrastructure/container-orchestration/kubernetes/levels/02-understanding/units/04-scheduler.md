# Scheduler: Auf welchem Rechner läuft der Pod?

**Unit-ID:** kubernetes-l2-04-scheduler · **Zeit:** 20 min

[← Controller: Wer erzeugt die gewünschten Pods?](03-controller.md) · [Kursübersicht](../index.md) · [kubelet und Runtime: Wie der Container startet →](05-kubelet.md)

## Lernziel und Vorwissen

Erkläre Scheduling mit Resource Requests und unterscheide Pending von einem gestarteten Container.

Vorwissen: [Controller: Wer erzeugt die gewünschten Pods?](03-controller.md).

## Ausgangssituation

Ein neuer Pod-Datensatz existiert. Er kann aber nicht auf einem beliebigen, bereits überlasteten Rechner starten. Wer trifft die Platzierungsentscheidung?

## Die Platzierungsaufgabe

Der **Scheduler** beobachtet Pods, die noch keinem Node zugewiesen sind. Er filtert ungeeignete Nodes, bewertet geeignete Kandidaten und bindet einen Pod an einen Node. Er startet keine Container.

Ein **Resource Request** ist eine angeforderte Ressourcenmenge. 1000m CPU entsprechen einer CPU-Einheit, 250m also einem Viertel. Der Scheduler betrachtet u. a. die verfügbaren anrechenbaren Ressourcen und bereits zugesagte Requests; er entscheidet nicht einfach anhand momentaner CPU-Auslastung.

Vereinfachtes Beispiel: Node A hat noch 200m CPU-Kapazität für Requests, Node B 700m. Unser Pod benötigt 250m. Unter sonst gleichen Bedingungen scheidet A aus; B ist geeignet. Tatsächliche Entscheidungen berücksichtigen weitere Regeln wie Speicher, Labels, Affinity (Platzierungspräferenzen/-regeln), Taints und Tolerations (Zulassungsbedingungen). Die Details sind optional für spätere Vertiefung.

```mermaid
flowchart LR
    P[Pod ohne Node] --> S[Scheduler]
    S -. zu wenig Request Kapazitaet .-> A[Node A 200m]
    S -->|Bindung| B[Node B 700m]
```

Der Bindungspfeil repräsentiert eine API-Änderung, keine Übertragung des Programmcodes. Wenn kein Node passt, bleibt der Pod unzugewiesen; der Scheduler versucht es später erneut.

**Pending** ist eine Pod-Phase, die auch andere Startprobleme umfassen kann. Sie ist kein Beweis, dass der Scheduler defekt ist. Events (Systemereignisse) liefern Hinweise.

Ein MiB (Mebibyte) entspricht 1.048.576 Bytes. In Kubernetes-YAML wird die Einheit als Mi angegeben.

## Typische Verständnisfragen

**Verteilt Kubernetes drei Pods immer über drei Nodes?**

Nein. Dafür müssen passende Verteilungsregeln, Nodes und Kapazitäten vorhanden sein.

**Ist ein Request ein Limit?**

Nein. Requests helfen bei Platzierung und Ressourcenverteilung; Limits begrenzen Nutzung. Level 3 behandelt das praktisch.

**Erstellt der Scheduler automatisch neue Rechner?**

Nein. Ein zusätzlicher Infrastruktur- oder Autoscaling-Mechanismus wäre nötig.

## Mini-Übung und Selbstcheck

Ein Pod braucht 250m CPU und 128 MiB RAM. Node A hat 300m/64 MiB frei, Node B 200m/512 MiB. Wo passt er?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Auf keinen der beiden Nodes unter den vereinfachten Annahmen. A hat zu wenig RAM, B zu wenig CPU. Kapazität erhöhen oder begründete Requests/Platzierungsregeln prüfen.

</details>

## Merksatz und nächster Schritt

Erkläre Scheduling mit Resource Requests und unterscheide Pending von einem gestarteten Container. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: kubelet und Runtime: Wie der Container startet.

[← Controller: Wer erzeugt die gewünschten Pods?](03-controller.md) · [Kursübersicht](../index.md) · [kubelet und Runtime: Wie der Container startet →](05-kubelet.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/scheduling-eviction/kube-scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)
- [Kubernetes: concepts/architecture](https://kubernetes.io/docs/concepts/architecture/)

- [Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
