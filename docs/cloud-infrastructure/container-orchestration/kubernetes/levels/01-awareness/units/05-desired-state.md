# Sollzustand statt manueller Befehlsfolge

**Unit-ID:** kubernetes-l1-05-desired-state · **Zeit:** 20 min

[← Cluster, Node und Pod](04-cluster-pods.md) · [Kursübersicht](../index.md) · [Wann Kubernetes sinnvoll ist – und wann nicht →](06-choose-platform.md)

## Lernziel und Vorwissen

Erkläre deklarative Konfiguration, Reconciliation und den Unterschied zwischen Deployment und Service.

Vorwissen: [Cluster, Node und Pod](04-cluster-pods.md).

## Ausgangssituation

Unser Cluster soll drei Order-Instanzen betreiben. Ein Pod verschwindet. Muss jemand jetzt einen Startbefehl ausführen?

## Absicht ausdrücken

Ein imperativer Befehl beschreibt eine Aktion, z. B. starte jetzt einen Prozess auf Server 2. Eine **deklarative** Beschreibung formuliert ein Ziel, z. B. drei Instanzen der Version v1. Der **Desired State** ist dieser Sollzustand. **Actual State** bezeichnet den beobachteten Istzustand.

Eine **Reconciliation** ist der wiederholte Soll-Ist-Abgleich. Ein **Controller** ist ein Regelkreis, der Abweichungen beobachtet und geeignete Änderungen anstößt. Das ist ähnlich wie eine Temperaturregelung, jedoch besteht Kubernetes aus mehreren spezialisierten Regelkreisen.

```mermaid
flowchart TD
    S[Soll 3 Pods] --> C[Controller vergleicht]
    A[Beobachtet 2 Pods] --> C
    C -->|Ersatz anfordern| N[Neuer Pod]
    N --> O[Beobachteter Zustand]
    O --> C
```

Der Rückpfeil ist die erneute Beobachtung. Das Diagramm vereinfacht den Ablauf; der Controller startet den Container nicht selbst. Die Ausführung erfolgt über weitere Komponenten, die Level 2 erklärt.

Ein **Deployment** ist ein Kubernetes-Objekt, mit dem wir den gewünschten Zustand austauschbarer Pods beschreiben, einschließlich Anzahl und Vorlage. Ein **Service** ist ein anderes Objekt: Er stellt eine stabile Netzwerkadresse für passende Pods bereit. So löst das Deployment die Frage nach der gewünschten Ausführung, der Service die Frage nach Erreichbarkeit.

```mermaid
flowchart LR
    D[Deployment Soll 3] -. verwaltet .-> P1[Pod A]
    D -. verwaltet .-> P2[Pod B]
    D -. verwaltet .-> P3[Pod C]
    Client -->|Netzwerk| S[Service]
    S --> P1
    S --> P2
    S --> P3
```

Die gestrichelten Pfeile sind Steuerung, die durchgezogenen Netzwerkverkehr. Der Service erzeugt keine Pods. Wenn alle Pods fehlerhaft sind oder keine Ressourcen frei sind, kann die gewünschte Anzahl gesunder Instanzen unerreichbar bleiben.

## Typische Verständnisfragen

**Was passiert, wenn ich drei Pods von Hand starte?**

Ohne geeigneten übergeordneten Controller gibt es keine Deployment-Replikatsgarantie. Ein kubelet kann Container in einem vorhandenen Pod gemäß Restart Policy neu starten.

**Warum nicht einfach ein Skript?**

Ein Skript kann eine Aktion ausführen; der Regelkreis überwacht Änderungen fortlaufend. Ein gutes eigenes System könnte das ebenfalls leisten, Kubernetes standardisiert es.

**Garantiert replicas: 3 sofort drei gesunde Pods?**

Nein. Das ist ein Ziel, keine Erfolgsmeldung.

## Mini-Übung und Selbstcheck

Soll drei, beobachtet zwei. Welche Komponente fordert Ersatz an? Welche sorgt dafür, dass Clients den neuen Pod finden?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Die für das Deployment bzw. ReplicaSet zuständige Controller-Kette fordert einen Ersatz-Pod an. Service und zugehörige Netzwerkmechanismen berücksichtigen passende bereite Backends; Details in Level 2.

</details>

## Merksatz und nächster Schritt

Erkläre deklarative Konfiguration, Reconciliation und den Unterschied zwischen Deployment und Service. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Wann Kubernetes sinnvoll ist – und wann nicht.

[← Cluster, Node und Pod](04-cluster-pods.md) · [Kursübersicht](../index.md) · [Wann Kubernetes sinnvoll ist – und wann nicht →](06-choose-platform.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/architecture/controller](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Kubernetes: concepts/overview/working-with-objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Kubernetes: concepts/services-networking/service](https://kubernetes.io/docs/concepts/services-networking/service/)
