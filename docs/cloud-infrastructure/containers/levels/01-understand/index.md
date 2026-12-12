# Container – Level 1: Understand

## Messbare Lernziele
Image, Container und Registry unterscheiden; Container von virtuellen Maschinen abgrenzen.

## Theorie und technische Abläufe
Ein Image ist ein paketierter Dateisystem- und Laufzeitentwurf. Ein Container ist eine laufende oder gestoppte Instanz daraus. Eine Registry speichert Images. Container teilen typischerweise den Kernel des Hosts, nutzen aber Isolation und Ressourcenbegrenzung. Ein Tag kann geändert werden; ein Digest identifiziert einen konkreten Inhalt. Ein Image ist keine Datenbanksicherung.

## Beispiel und Trade-offs
Eine API wird als Image gebaut, getestet und in eine Registry geladen. Die gleiche Version kann in unterschiedlichen Umgebungen gestartet werden. Betriebssystemkernel, Konfiguration, Netzwerk und persistente Daten bleiben Umgebungsaufgaben.

## Definition of Done
Die drei Begriffe korrekt erklären und begründen, warum ein Digest reproduzierbarer als ein beweglicher Tag ist.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Concepts](https://kubernetes.io/docs/concepts/)
- [Container Images](https://kubernetes.io/docs/concepts/containers/images/)
