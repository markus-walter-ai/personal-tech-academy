# Praktische Übungen

## Reconciliation modellieren (30 min)

**Ziel:** Steuerungspfad korrekt darstellen

**Setup:** Mermaid oder Papier

1. Zeichne den Ablauf eines Deployments mit zwei Replikaten.
2. Markiere Persistenz, Scheduling, Start und Status.
3. Zeichne einen separaten HTTP-Datenpfad.

**Erfolgskriterien**

- API, Controller, Scheduler und kubelet korrekt
- Kein fachlicher HTTP-Traffic über etcd

**Hinweis:** Controller erstellen Objekte; Scheduler platziert Pods.

[Lösung erst nach dem Versuch öffnen](solutions/exercise-1.md)
