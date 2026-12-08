# Wann Kubernetes sinnvoll ist – und wann nicht

**Unit-ID:** kubernetes-l1-06-choose-platform · **Zeit:** 15 min

[← Sollzustand statt manueller Befehlsfolge](05-desired-state.md) · [Kursübersicht](../index.md) · [Abschlussübungen →](../practice.md)

## Lernziel und Vorwissen

Bewerte drei Betriebsszenarien anhand von Aufwand, Bedarf und Grenzen.

Vorwissen: [Sollzustand statt manueller Befehlsfolge](05-desired-state.md).

## Ausgangssituation

Wir wissen jetzt, was Kubernetes koordiniert. Sollte jedes Softwareprojekt einen Cluster verwenden?

## Eine Entscheidung statt eines Dogmas

Kubernetes bietet gemeinsame Mechanismen für Ausführung, Platzierung, Erreichbarkeit und Änderungen vieler Anwendungen. Es bringt aber auch Betriebsaufwand: Cluster-Updates, Netzwerk, Zugriffsrechte, Ressourcenplanung und Fehlersuche. Ein Managed Kubernetes übernimmt einige Infrastrukturaufgaben, nicht die Verantwortung für Anwendung und Daten.

| Szenario | Einfachere Option | Wann Kubernetes interessant wird |
|---|---|---|
| Statische Tech-Doku | GitHub Pages | Meist gar nicht |
| Einzelne interne API | VM mit Dienstmanager oder Managed Container Service | Gemeinsame Plattformanforderung, vorhandene Cluster-Infrastruktur |
| Viele unabhängige Dienste | Managed Container Platform oder Kubernetes | Einheitliche Ausführung, Deployments und Plattformstandards |

Ein **Rollout** ist die kontrollierte Einführung einer neuen Softwareversion, ein **Rollback** die Rücknahme einer Änderung. Kubernetes kann den Austausch von Pods steuern. Es garantiert nicht, dass die neue Software korrekt ist, dass Datenbankänderungen rückgängig werden oder dass Nutzer nie einen Fehler erleben.

## Gesamtbild

```mermaid
flowchart TD
    Git[Code] --> Img[Container Image]
    Img --> Pods[Pods auf Nodes]
    Intent[Deployment Sollzustand] -. Controller .-> Pods
    Client --> Service
    Service --> Pods
```

Code wird paketiert, Pods führen das Image aus, das Deployment beschreibt die Absicht, der Service bietet Zugang. Die Grafik ist bewusst noch ohne interne Control-Plane-Komponenten; sie kommen im nächsten Level.

**Transfer:** Unser statischer Academy-Renderer braucht kein Kubernetes. Das ist selbst ein gutes Architekturbeispiel.

## Typische Verständnisfragen

**Ersetzt Kubernetes CI/CD?**

Nein. Continuous Integration/Delivery baut, testet und liefert Software; Kubernetes führt bereitgestellte Workloads aus.

**Macht Kubernetes eine Anwendung automatisch sicher?**

Nein. Anwendungscode, Berechtigungen, Netzwerkregeln, Image-Sicherheit und Betrieb müssen separat gestaltet werden.

**Muss ich für Level 1 einen Cluster haben?**

Nein. Es genügt, das Modell erklären und anwenden zu können.

## Mini-Übung und Selbstcheck

Erkläre in 90 Sekunden, warum der Order Service auf Kubernetes laufen könnte und warum deine Tech Academy es nicht benötigt.

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Der Order Service benötigt möglicherweise mehrere Instanzen, automatischen Soll-Ist-Abgleich und stabile Erreichbarkeit; ein bestehender Cluster kann das standardisieren. Statische HTML-Dateien benötigen nur Hosting. Aufwand und Anforderungen entscheiden.

</details>

## Merksatz und nächster Schritt

Bewerte drei Betriebsszenarien anhand von Aufwand, Bedarf und Grenzen. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Jetzt folgt die zusammenhängende Abschlussübung.

[← Sollzustand statt manueller Befehlsfolge](05-desired-state.md) · [Kursübersicht](../index.md) · [Abschlussübungen →](../practice.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview](https://kubernetes.io/docs/concepts/overview/)
- [Kubernetes: concepts/architecture/controller](https://kubernetes.io/docs/concepts/architecture/controller/)
