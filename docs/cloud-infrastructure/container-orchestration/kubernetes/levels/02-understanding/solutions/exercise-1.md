# Lösung: Reconciliation modellieren

Siehe Sequenzdiagramm der Theorie. Deployment Controller erzeugt/aktualisiert ReplicaSet, ReplicaSet Controller erzeugt Pods, Scheduler bindet sie, kubelet startet Container. Service-Datenverkehr ist davon unabhängig.
