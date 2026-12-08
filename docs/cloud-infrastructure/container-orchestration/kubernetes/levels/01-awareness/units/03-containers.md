# Warum wir Anwendungen paketieren

**Unit-ID:** kubernetes-l1-03-containers · **Zeit:** 15 min

[← Warum mehrere Instanzen nicht reichen](02-many-instances.md) · [Kursübersicht](../index.md) · [Cluster, Node und Pod →](04-cluster-pods.md)

## Lernziel und Vorwissen

Erkläre Image, Container, Registry und Runtime und verfolge den Weg vom Build zur Ausführung.

Vorwissen: [Warum mehrere Instanzen nicht reichen](02-many-instances.md).

## Ausgangssituation

Server 1 nutzt eine andere Python-Version als Server 2. Wie stellen wir dieselbe Anwendungsversion reproduzierbar bereit?

## Paket statt Installationsanleitung

Ein **Image** ist ein Paket mit dem Dateisystem und Metadaten, die für die Ausführung der Anwendung benötigt werden. Es enthält etwa Python, Bibliotheken und unseren Code. Ein **Container** ist eine Instanz dieses Images, deren Prozesse in einer isolierten Umgebung laufen. Eine **Container Runtime** ist die Software, die Container tatsächlich erzeugt, startet und beendet.

Eine **Registry** speichert Images. Der Build erzeugt das Image; der Start verwendet es. Diese Aufgaben müssen nicht auf derselben Maschine stattfinden.

```mermaid
flowchart LR
    Git[Code] --> Build[Image Build]
    Build --> Registry[Registry]
    Registry --> Runtime[Container Runtime]
    Runtime --> Proc[Order Container]
```

Der erste Pfeil steht für Paketierung, der zweite für Upload, der dritte für Download und der letzte für Ausführung. Ein Tag wie order-service:v1 ist ein Name für eine Image-Version; ein **Digest** ist eine Inhaltskennung, die einen konkreten Inhalt festlegt.

Container teilen typischerweise den Kernel des Hosts, also den zentralen Teil des Betriebssystems. Eine virtuelle Maschine besitzt hingegen einen eigenen Gastkernel. Container sind nicht automatisch sichere Mandantengrenzen. Sie lösen auch nicht die Platzierung auf mehreren Rechnern.

Mehr dazu: [Container-Grundlagen](../../../../../containers/levels/01-awareness/index.md).

## Typische Verständnisfragen

**Ist Docker dasselbe wie Kubernetes?**

Nein. Docker kann Images bauen und Container ausführen. Kubernetes koordiniert Workloads; es verwendet eine kompatible Runtime.

**Wird das Image bei jedem Start neu gebaut?**

Nein. Die Runtime verwendet ein vorhandenes Image, das gegebenenfalls aus der Registry geholt wird.

**Speichert ein Image meine Bestellungen?**

Nicht laufend veränderte Bestelldaten. Persistenz benötigt einen eigenen Lebenszyklus.

## Mini-Übung und Selbstcheck

Ordne Build, Registry, Image, Runtime und Container in die richtige Reihenfolge ein. Warum reicht ein Image allein nicht?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Build erzeugt Image, Registry speichert es, Runtime startet einen Container daraus. Ein Image ist noch kein laufender Prozess und entscheidet nicht, auf welchem Rechner er laufen soll.

</details>

## Merksatz und nächster Schritt

Erkläre Image, Container, Registry und Runtime und verfolge den Weg vom Build zur Ausführung. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Cluster, Node und Pod.

[← Warum mehrere Instanzen nicht reichen](02-many-instances.md) · [Kursübersicht](../index.md) · [Cluster, Node und Pod →](04-cluster-pods.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts](https://kubernetes.io/docs/concepts/)
