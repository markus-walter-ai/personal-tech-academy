# Praktische Übungen

## HTTP-Dienst deployen und skalieren (45 min)

**Ziel:** Deployment und Service mit Evidenz betreiben

**Setup:** Isolierter kind Cluster; siehe ../../lab/README.md

1. Lies das Manifest und sage den Sollzustand voraus.
2. Führe das Lab-Prüfskript aus; untersuche Deployment und EndpointSlices.
3. Erkläre die beobachtete HTTP-Antwort und Skalierung.

**Erfolgskriterien**

- HTTP 200 mit erwartetem Inhalt
- Zwei und anschließend drei bereite Replikate und Wiederherstellung nachvollzogen

**Hinweis:** Prüfe Selector und Labels getrennt.

[Lösung erst nach dem Versuch öffnen](solutions/exercise-1.md)

## Rollout und Rollback planen (30 min)

**Ziel:** Eine fehlerhafte Version erkennen und zurücknehmen

**Setup:** Wegwerfcluster oder gedankliche Simulation

1. Erkläre maxSurge und maxUnavailable.
2. Plane ein Update mit einer absichtlich nicht existierenden Image-Referenz im Lab und beobachte rollout status.
3. Erkläre, wie rollout undo und anschließende Readiness-Prüfung funktionieren.

**Erfolgskriterien**

- Kein Eingriff in Produktion
- Fehler anhand von Events und Rolloutstatus erkannt
- Rollback und Verifikation korrekt

**Hinweis:** Ein Rollback ändert die Deployment-Revision, nicht eine bereits migrierte Datenbank.

[Lösung erst nach dem Versuch öffnen](solutions/exercise-2.md)
