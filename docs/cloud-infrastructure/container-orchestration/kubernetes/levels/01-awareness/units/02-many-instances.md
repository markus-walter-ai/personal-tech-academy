# Warum mehrere Instanzen nicht reichen

**Unit-ID:** kubernetes-l1-02-many-instances · **Zeit:** 20 min

[← Vom Programm zum laufenden Dienst](01-one-server.md) · [Kursübersicht](../index.md) · [Warum wir Anwendungen paketieren →](03-containers.md)

## Lernziel und Vorwissen

Unterscheide Skalierung, Verfügbarkeit und Lastverteilung; begründe eine Redundanzentscheidung.

Vorwissen: [Vom Programm zum laufenden Dienst](01-one-server.md).

## Ausgangssituation

Eine Instanz unseres Order Service schafft in einem vereinfachten Lasttest 100 Anfragen pro Sekunde. Was tun wir bei 240 Anfragen pro Sekunde oder bei einem Serverausfall?

## Kopien der Anwendung

Eine **Instanz** ist eine einzelne Ausführung derselben Anwendung. Eine **Replik** ist eine gleichartige Kopie. Bei horizontaler Skalierung fügen wir Instanzen hinzu; vertikale Skalierung vergrößert beispielsweise CPU oder RAM eines Rechners. RAM ist Arbeitsspeicher, CPU stellt Rechenzeit bereit.

Nehmen wir drei Instanzen mit jeweils 100 Anfragen/s an. Rechnerisch ergibt das 300 Anfragen/s, wenn Last und Ressourcen unabhängig sind. In Wirklichkeit begrenzen gemeinsame Datenbanken, Netzwerk, ungleich verteilte Last und andere Faktoren den Durchsatz. Die Zahlen sind keine Messung.

```mermaid
flowchart TD
    C[Client] --> LB[Load Balancer]
    LB --> A[Order A auf Server 1]
    LB --> B[Order B auf Server 2]
    LB --> D[Order C auf Server 3]
```

Ein **Load Balancer** ist ein Mechanismus, der Verbindungen oder Anfragen auf mehrere Ziele verteilt. Der Client muss nicht wissen, welche Instanz antwortet. Das Diagramm zeigt nur den Hinweg; Antworten gehen über den jeweiligen Verbindungsweg zurück. Der Load Balancer selbst benötigt gegebenenfalls ebenfalls Redundanz.

Fällt Server 2 aus, bleiben rechnerisch 200 Anfragen/s Kapazität. Bei 240 Anfragen/s reicht das nicht. Mehr Instanzen verbessern daher nicht automatisch die Verfügbarkeit unter Last. **Redundanz** heißt, eine Funktion mehrfach bereitzustellen. **Verfügbarkeit** beschreibt, ob Nutzer die Funktion tatsächlich verwenden können.

## Neue Betriebsaufgaben

Jemand muss Rechner auswählen, Instanzen starten, deren Zustand prüfen, die Zieladressen des Load Balancers pflegen und Softwareupdates koordinieren. Bei drei Diensten geht das vielleicht manuell; bei vielen Diensten wächst der Aufwand.

Die Anwendung muss für austauschbare Instanzen geeignet sein. Eine Bestellung ausschließlich im RAM einer Instanz wäre bei deren Verlust weg; das Beispiel hält deshalb zunächst keine echten Daten.

## Typische Verständnisfragen

**Müssen drei Instanzen auf drei Rechnern laufen?**

Nicht zwingend. Für Schutz vor einem Rechnerausfall müssen sie jedoch über geeignete Ausfallgrenzen verteilt werden.

**Ist Lastverteilung gleich Skalierung?**

Nein. Lastverteilung nutzt vorhandene Instanzen; Skalierung verändert Kapazität oder Anzahl.

**Kann ich eine Datenbank genauso kopieren?**

Nicht ohne Regeln zur Datenkonsistenz, Replikation und Wiederherstellung.

## Mini-Übung und Selbstcheck

Bei 240 Anfragen/s und drei Instanzen fällt eine aus. Reicht die übrige Kapazität? Welche Maßnahmen wären denkbar?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Unter den Beispielannahmen bleiben 200 Anfragen/s, also fehlen 40. Ersatzinstanz starten, zusätzliche Kapazität vorhalten oder Last kontrolliert begrenzen. Eine gemeinsame Engstelle muss separat untersucht werden.

</details>

## Merksatz und nächster Schritt

Unterscheide Skalierung, Verfügbarkeit und Lastverteilung; begründe eine Redundanzentscheidung. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Warum wir Anwendungen paketieren.

[← Vom Programm zum laufenden Dienst](01-one-server.md) · [Kursübersicht](../index.md) · [Warum wir Anwendungen paketieren →](03-containers.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview](https://kubernetes.io/docs/concepts/overview/)
