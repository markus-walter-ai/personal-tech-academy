# Networking – Level 1: Understand

## Messbare Lernziele
IP, TCP-Port, DNS und HTTP unterscheiden und einen einfachen Request verfolgen.

## Theorie
DNS löst einen Namen in Adressen auf. IP transportiert Pakete zwischen Netzen; TCP stellt eine zuverlässige Byte-Verbindung bereit, adressiert über Ports. HTTP definiert Anfragen und Antworten auf Anwendungsebene. HTTPS schützt HTTP per TLS. Ein erfolgreicher DNS-Lookup garantiert weder eine TCP-Verbindung noch HTTP-Erfolg.

## Beispiel und Trade-offs
Eine API ist unter einem stabilen Namen erreichbar, während sich ihre Backend-Adressen ändern. Timeouts, DNS-Fehler und HTTP-Fehler gehören zu unterschiedlichen Diagnoseschichten.

## Definition of Done
Einen Request als DNS → Verbindung → HTTP/TLS erklären und Fehler den Schichten zuordnen.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
