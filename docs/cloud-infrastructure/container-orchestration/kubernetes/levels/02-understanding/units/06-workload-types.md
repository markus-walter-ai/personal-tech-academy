# Deployment, StatefulSet, Job und DaemonSet

**Unit-ID:** kubernetes-l2-06-workload-types · **Zeit:** 20 min

[← kubelet und Runtime: Wie der Container startet](05-kubelet.md) · [Kursübersicht](../index.md) · [Vom Pod zum stabilen Netzwerkzugriff →](07-service-networking.md)

## Lernziel und Vorwissen

Wähle die passende Workload-Art und erkläre den Unterschied zwischen stabiler Identität und Datensicherung.

Vorwissen: [kubelet und Runtime: Wie der Container startet](05-kubelet.md).

## Ausgangssituation

Unser Order-Service läuft dauerhaft. Was ist mit Datenbanken, einmaligen Importen und einem Überwachungsagenten pro Node?

## Die Absicht entscheidet

Ein **Workload** ist eine auszuführende Anwendung oder Arbeitslast. Kubernetes bietet unterschiedliche Objektarten, weil nicht alle Prozesse denselben Lebenszyklus haben.

| Objekt | Typischer Zweck | Beispiel |
|---|---|---|
| Deployment | Austauschbare langfristige Replikate | Order HTTP API |
| StatefulSet | Stabile Pod-Identitäten, geordnete Operationen, ggf. zugeordnete Volumes | Zustandsbehafteter Datenbankknoten |
| Job | Endliche Arbeit mit erfolgreichem Abschluss | Einmaliger Datenimport |
| CronJob | Wiederkehrende zeitgesteuerte Jobs | Nächtlicher Bericht |
| DaemonSet | Pod auf ausgewählten Nodes | Node-Telemetrie-Agent |

```mermaid
flowchart LR
    D[Deployment] --> A[Order Pods]
    J[Job] --> B[Import bis Abschluss]
    S[StatefulSet] --> C[Stabile Identitaeten]
    DS[DaemonSet] --> E[Node Agent]
```

Die Pfeile stehen für den jeweils verwalteten Ausführungstyp, nicht für Kommunikation zwischen Anwendungen.

**Stateless** bedeutet hier, dass eine Instanz keine unverzichtbaren, nur lokal gespeicherten Zustände für weitere Requests benötigt. **Stateful** bezeichnet Anwendungen, deren Instanzen oder Daten einen wichtigen persistenten Zustand haben. Ein PersistentVolume (PV) repräsentiert Speicher, ein PersistentVolumeClaim (PVC) fordert Speicher an. Ein StatefulSet kann PVCs pro Replikat verwalten. Es repliziert aber nicht automatisch Daten und ersetzt kein Datenbank-Backup.

Für das spätere Referenzsystem kann eine externe Managed Database einfacher als eine selbstbetriebene Datenbank im Cluster sein.

## Typische Verständnisfragen

**Muss jede Datenbank in einem StatefulSet laufen?**

Nein. Externe oder Managed Databases sind häufig sinnvolle Alternativen.

**Was passiert, wenn ein Job erfolgreich endet?**

Das ist sein gewünschter Abschluss, kein Grund, den Prozess dauerhaft laufen zu lassen.

**Läuft ein DaemonSet auf jedem Node?**

Auf den dafür geeigneten Nodes; Auswahlregeln und Tolerations können die Menge begrenzen.

## Mini-Übung und Selbstcheck

Wähle Objektarten für Order API, einmalige Migration und Node-Logagent. Was muss bei einer Datenbank zusätzlich geklärt werden?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Deployment, Job, DaemonSet. Datenbank: dauerhafte Speicherung, Replikation, Backups, Restore und Betriebsverantwortung separat klären; ggf. StatefulSet oder externer Dienst.

</details>

## Merksatz und nächster Schritt

Wähle die passende Workload-Art und erkläre den Unterschied zwischen stabiler Identität und Datensicherung. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Vom Pod zum stabilen Netzwerkzugriff.

[← kubelet und Runtime: Wie der Container startet](05-kubelet.md) · [Kursübersicht](../index.md) · [Vom Pod zum stabilen Netzwerkzugriff →](07-service-networking.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts](https://kubernetes.io/docs/concepts/)
- [Kubernetes: concepts/workloads/controllers/deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Jobs](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [DaemonSets](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/)
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
