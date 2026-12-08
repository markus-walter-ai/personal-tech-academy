# Wie wir dem Cluster einen Auftrag geben

**Unit-ID:** kubernetes-l2-01-api-object · **Zeit:** 20 min

[← Kursübersicht](../index.md) · [Kursübersicht](../index.md) · [API Server und etcd: Wo lebt der Zustand? →](02-api-server-etcd.md)

## Lernziel und Vorwissen

Lies apiVersion, kind, metadata, spec und status und unterscheide Git-Datei von API-Objekt.

Vorwissen: [Level 1](../../01-awareness/index.md), [Container](../../../../../containers/levels/01-awareness/index.md) und [Networking](../../../../../networking/levels/01-awareness/index.md).

## Ausgangssituation

Unser Deployment soll drei Order-Pods ausführen. Wo wird dieser Wunsch gespeichert und wie gelangt er dorthin?

## Eine API als Vertrag

Die Kubernetes API ist eine HTTP-Schnittstelle für Clusterobjekte. Ein **API-Objekt** ist ein strukturierter Datensatz, der im Cluster eine Ressource repräsentiert. Ein **Manifest** ist eine Datei mit der gewünschten Objektbeschreibung, oft in YAML (einem strukturierten Textformat). **kubectl** ist ein Kommandozeilenclient, der API-Aufrufe ausführt.

Ein stark verkürzter, nicht vollständiger Ausschnitt:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-service
spec:
  replicas: 3
```

- apiVersion: Version der betreffenden API-Gruppe.
- kind: Objektart, hier Deployment.
- metadata: Identität und weitere Metadaten wie Name und Labels.
- spec: gewünschte Eigenschaften.
- status: vom System beobachteter Zustand, sofern der Ressourcentyp ihn besitzt.

Das Beispiel ist absichtlich nicht ausführbar: Ein vollständiges Deployment benötigt unter anderem Pod-Vorlage und Selector, die später eingeführt werden.

```mermaid
sequenceDiagram
    participant G as Manifest in Git
    participant K as kubectl
    participant A as Kubernetes API
    G->>K: Datei lesen
    K->>A: Gewuenschtes Objekt uebermitteln
    A-->>K: API Antwort
```

Der Rückpfeil bestätigt die API-Verarbeitung, nicht die Verfügbarkeit der Anwendung. Git und API-Zustand sind verschiedene Dinge. Ändert jemand die Datei in Git, passiert ohne zuständige CI/CD- oder GitOps-Automatisierung noch nichts im Cluster. GitOps bezeichnet den Ansatz, gewünschten Deployment-Zustand aus Git abzugleichen.

**Namespace**: ein Namensbereich für viele Objektarten. order-service kann in test und prod getrennt existieren; Nodes sind dagegen clusterweit. Namespaces allein sind keine harte Sicherheitsgrenze.

## Typische Verständnisfragen

**Ist das Manifest die laufende Anwendung?**

Nein. Es beschreibt Objekte, die andere Komponenten umsetzen.

**Schreibt kubectl direkt in eine Datenbank?**

Nein. Es spricht die Kubernetes API an.

**Kann ich status in Git als Sollzustand setzen?**

Bei üblichen spec/status-Objekten verwaltet das System den Status; dein gewünschter Zustand gehört in spec.

## Mini-Übung und Selbstcheck

Lies den YAML-Ausschnitt: Was ist der gewünschte Zustand? Was müsste ich prüfen, bevor ich Erfolg melde?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

replicas: 3 ist die gewünschte Anzahl. API-Annahme reicht nicht; prüfe Deployment-Status, Pod-Bereitschaft und einen tatsächlichen HTTP-Aufruf.

</details>

## Merksatz und nächster Schritt

Lies apiVersion, kind, metadata, spec und status und unterscheide Git-Datei von API-Objekt. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: API Server und etcd: Wo lebt der Zustand?.

[← Kursübersicht](../index.md) · [Kursübersicht](../index.md) · [API Server und etcd: Wo lebt der Zustand? →](02-api-server-etcd.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview/working-with-objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Kubernetes: concepts/overview/components](https://kubernetes.io/docs/concepts/overview/components/)
