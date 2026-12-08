# Kubernetes – Level 1: Awareness

## Start hier

Du brauchst noch keine Kubernetes-Begriffe zu kennen. Wir beginnen mit einer einzelnen Python-Anwendung und entwickeln die Architektur schrittweise. Keine Installation für diesen Kurs.

**[Erste Lerneinheit starten →](units/01-one-server.md)**

**Lernzeit:** ca. 105 Minuten für die Einheiten, zusätzlich 35 Minuten für Abschlussübungen und Fragen. Richtwerte inklusive Mini-Checks. Teile das Lernen in 1–2 Einheiten pro Tag.

## Vorwissen überprüfen

Kannst du erklären, was ein laufendes Programm ist? Wenn nicht, kein Problem: Einheit 1 führt Prozess, Server und HTTP ein. 

Wir verwenden das fiktive [Order-Service-Referenzsystem](../../../../../reference-system/index.md). Du kannst auch direkt anfangen; die späteren Erweiterungen sind nicht vorausgesetzt.

## Geführter Lernpfad

| Nr. | Einheit | Zeit | Lernziel |
|---|---|---:|---|
| 1 | [Vom Programm zum laufenden Dienst](units/01-one-server.md) | 15 min | Erkläre den Unterschied zwischen Programm, Prozess und Server anhand einer HTTP-Anfrage. |
| 2 | [Warum mehrere Instanzen nicht reichen](units/02-many-instances.md) | 20 min | Unterscheide Skalierung, Verfügbarkeit und Lastverteilung; begründe eine Redundanzentscheidung. |
| 3 | [Warum wir Anwendungen paketieren](units/03-containers.md) | 15 min | Erkläre Image, Container, Registry und Runtime und verfolge den Weg vom Build zur Ausführung. |
| 4 | [Cluster, Node und Pod](units/04-cluster-pods.md) | 20 min | Ordne Cluster, Node, Pod und Container anhand einer konkreten Verteilung ein. |
| 5 | [Sollzustand statt manueller Befehlsfolge](units/05-desired-state.md) | 20 min | Erkläre deklarative Konfiguration, Reconciliation und den Unterschied zwischen Deployment und Service. |
| 6 | [Wann Kubernetes sinnvoll ist – und wann nicht](units/06-choose-platform.md) | 15 min | Bewerte drei Betriebsszenarien anhand von Aufwand, Bedarf und Grenzen. |

Lies die Einheiten in Reihenfolge, mache die Mini-Übung ohne Vorlage und öffne danach die Lösung. Springe nur weiter, wenn du den Merksatz selbst erklären kannst. Fachliche Vertiefung ist optional; die einzelnen Quellen dienen zum Nachschlagen.

## Abschluss

- [Zusammenhängende praktische Übung](practice.md)
- [Interviewfragen](interview.md)
- [Wissensprüfung](quiz.md)

## Definition of Done

Erkläre den Weg vom Code zum Container, die Notwendigkeit mehrerer Instanzen, Pod/Node/Deployment/Service und die Grenzen von Kubernetes. Begründe zwei geeignete und einen ungeeigneten Einsatzfall. Bei Unsicherheit gehe zur entsprechenden Einheit zurück. Lesen allein ist kein Kompetenznachweis.

[Kubernetes-Übersicht](../../index.md) · [Level 2 – Understanding](../02-understanding/index.md)
