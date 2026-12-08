# Vom Programm zum laufenden Dienst

**Unit-ID:** kubernetes-l1-01-one-server · **Zeit:** 15 min

[← Kursübersicht](../index.md) · [Kursübersicht](../index.md) · [Warum mehrere Instanzen nicht reichen →](02-many-instances.md)

## Lernziel und Vorwissen

Erkläre den Unterschied zwischen Programm, Prozess und Server anhand einer HTTP-Anfrage.

Allgemeines Softwareverständnis; kein Kubernetes-Wissen, keine Installation.

## Ausgangssituation

Du hast einen Python Order Service geschrieben. Der Code liegt im Git-Repository. Warum kann ein Kunde noch keine Bestellung abrufen?

## Vom Code zur Antwort

Code ist eine Beschreibung von Verhalten. Erst wenn ein Interpreter (hier Python) den Code ausführt, entsteht ein **Prozess**: ein laufendes Programm mit Arbeitsspeicher und CPU-Zeit. Ein **Server** ist hier ein Rechner, auf dem dieser Prozess dauerhaft läuft. Er kann physisch oder virtuell sein.

Unser Prozess lauscht auf Port 8000. Ein **Port** ist eine nummerierte Kommunikationsadresse innerhalb eines Rechners bzw. Netzwerk-Namensraums. Ein Client (z. B. eine Web-App) sendet eine HTTP-Anfrage. HTTP definiert die Struktur von Anfragen und Antworten. Die **API** ist die vereinbarte Schnittstelle unserer Anwendung. GET /orders/42 könnte die fiktive Bestellung 42 zurückgeben.

```mermaid
flowchart LR
    A[Client] -->|GET /orders/42| B[Order Prozess auf Server A]
    B -->|HTTP 200 und JSON| A
```

Der obere Pfeil steht für die Anfrage, der untere für die Antwort. JSON ist ein Textformat für strukturierte Daten; HTTP 200 signalisiert hier Erfolg. Die folgenden Beispiele verwenden denselben Order Service. Am Anfang gibt es keine echte Datenbank; die Antwort ist fest vorgegeben.

**Gedankenexperiment:** Wir starten den Prozess, beenden unser Terminal und verlieren den Prozess, wenn er daran gebunden ist. Ein echter Betrieb benötigt einen Mechanismus, der den Prozess unabhängig von einer Benutzeranmeldung am Leben hält. Ein Dienstmanager auf dem Server könnte das übernehmen. Kubernetes ist hierfür noch nicht erforderlich.

## Grenzen

Wenn der Server Strom verliert, hilft ein lokaler Neustartmechanismus auf genau diesem Server nicht. Auch ein zweiter Prozess auf demselben ausgefallenen Rechner wäre nicht erreichbar.

## Typische Verständnisfragen

**Ist ein Server ein Prozess?**

Nein. Ein Server kann mehrere Prozesse ausführen. In anderen Zusammenhängen bezeichnet Server auch ein antwortendes Programm; hier meinen wir den Rechner.

**Ist eine API dasselbe wie HTTP?**

Nein. HTTP ist ein Kommunikationsprotokoll. Die API beschreibt, welche Aufrufe und Antworten die Anwendung anbietet.

**Warum 8000?**

Der Port ist eine illustrative Konvention. Er ist nicht von Kubernetes vorgegeben.

## Mini-Übung und Selbstcheck

Zeichne Client, Server und Prozess. Markiere Port 8000 und erkläre, was passiert, wenn der Prozess beendet wird.

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Der Client sendet HTTP an die Adresse des Servers und den Port 8000. Ohne einen erreichbaren lauschenden Prozess erhält er keine erfolgreiche Antwort. Ein unabhängiger Neustartmechanismus könnte den Prozess erneut starten, sofern der Rechner funktioniert.

</details>

## Merksatz und nächster Schritt

Erkläre den Unterschied zwischen Programm, Prozess und Server anhand einer HTTP-Anfrage. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Warum mehrere Instanzen nicht reichen.

[← Kursübersicht](../index.md) · [Kursübersicht](../index.md) · [Warum mehrere Instanzen nicht reichen →](02-many-instances.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview](https://kubernetes.io/docs/concepts/overview/)
