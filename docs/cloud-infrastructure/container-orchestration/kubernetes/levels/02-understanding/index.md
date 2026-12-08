# Kubernetes – Level 2: Understanding

## Start hier

Du kennst nun das Problem, das Kubernetes löst. Jetzt öffnen wir die Black Box: vom API-Objekt bis zur laufenden Anwendung. Keine Installation für diesen Kurs.

**[Erste Lerneinheit starten →](units/01-api-object.md)**

**Lernzeit:** ca. 195 Minuten für die Einheiten, zusätzlich 50 Minuten für Abschlussübungen und Fragen. Richtwerte inklusive Mini-Checks. Teile das Lernen in 1–2 Einheiten pro Tag.

## Vorwissen überprüfen

Kannst du Image und Container unterscheiden, und DNS von HTTP abgrenzen? Kannst du Sollzustand, Pod, Deployment und Service in eigenen Worten erklären? Falls nicht, wiederhole [Container-Grundlagen](../../../../containers/levels/01-awareness/index.md), [Networking-Grundlagen](../../../../networking/levels/01-awareness/index.md) und [Level 1](../01-awareness/index.md). 

Wir verwenden das fiktive [Order-Service-Referenzsystem](../../../../../reference-system/index.md). Du kannst auch direkt anfangen; die späteren Erweiterungen sind nicht vorausgesetzt.

## Geführter Lernpfad

| Nr. | Einheit | Zeit | Lernziel |
|---|---|---:|---|
| 1 | [Wie wir dem Cluster einen Auftrag geben](units/01-api-object.md) | 20 min | Lies apiVersion, kind, metadata, spec und status und unterscheide Git-Datei von API-Objekt. |
| 2 | [API Server und etcd: Wo lebt der Zustand?](units/02-api-server-etcd.md) | 20 min | Erkläre die Rolle des API Servers und von etcd, ohne diese mit der Anwendungsdatenbank zu verwechseln. |
| 3 | [Controller: Wer erzeugt die gewünschten Pods?](units/03-controller.md) | 25 min | Verfolge Deployment → ReplicaSet → Pod und erkläre, warum mehrere Regelkreise nötig sind. |
| 4 | [Scheduler: Auf welchem Rechner läuft der Pod?](units/04-scheduler.md) | 20 min | Erkläre Scheduling mit Resource Requests und unterscheide Pending von einem gestarteten Container. |
| 5 | [kubelet und Runtime: Wie der Container startet](units/05-kubelet.md) | 20 min | Erkläre Start, Statusmeldung und Unterschied zwischen Container-Neustart und Ersatz-Pod. |
| 6 | [Deployment, StatefulSet, Job und DaemonSet](units/06-workload-types.md) | 20 min | Wähle die passende Workload-Art und erkläre den Unterschied zwischen stabiler Identität und Datensicherung. |
| 7 | [Vom Pod zum stabilen Netzwerkzugriff](units/07-service-networking.md) | 25 min | Verfolge einen HTTP-Aufruf über DNS, Service und EndpointSlices und erkläre Labels, Selector und Ports. |
| 8 | [Running ist nicht Ready](units/08-probes.md) | 20 min | Erkläre die drei Probe-Typen und entscheide, wann Traffic entfernt oder ein Container neugestartet wird. |
| 9 | [Der vollständige Weg von Git zur HTTP-Antwort](units/09-complete-flow.md) | 25 min | Zeichne die gesamte Steuerungs- und Datenkette aus dem Gedächtnis und trenne Ursache, Aktion und Nachweis. |

Lies die Einheiten in Reihenfolge, mache die Mini-Übung ohne Vorlage und öffne danach die Lösung. Springe nur weiter, wenn du den Merksatz selbst erklären kannst. Fachliche Vertiefung ist optional; die einzelnen Quellen dienen zum Nachschlagen.

## Abschluss

- [Zusammenhängende praktische Übung](practice.md)
- [Interviewfragen](interview.md)
- [Wissensprüfung](quiz.md)

## Definition of Done

Zeichne Steuerungs- und Datenpfad getrennt, ordne API Server, etcd, Controller, Scheduler, kubelet und Runtime zu. Erkläre Deployment/ReplicaSet, Workload-Typen, Service/EndpointSlices sowie Running/Ready. Diagnostiziere zwei hypothetische Fehler anhand des erlernten Modells. Bei Unsicherheit gehe zur entsprechenden Einheit zurück. Lesen allein ist kein Kompetenznachweis.

[Level 1 – Awareness](../01-awareness/index.md) · [Level 3 – Implementation](../03-implementation/index.md)
