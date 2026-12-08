# Praktische Übungen

## Incident 503 nach Rollout (40 min)

**Ziel:** Evidenzbasierte Mitigation auswählen

**Setup:** Fiktives Szenario; kein Produktionszugriff

1. Nach einem Release steigt HTTP 503 von 0,1 auf 20 Prozent; Pods Running, Ready 0/3.
2. Erstelle eine Diagnose-Reihenfolge mit konkreten kubectl-Befehlen und erwarteter Evidenz.
3. Schlage Mitigation, Verifikation und RCA vor.

**Erfolgskriterien**

- Readiness und EndpointSlices geprüft
- Rollback nur bei begründetem Zusammenhang
- Nutzerwirkung nach Mitigation überprüft

**Hinweis:** Running ist nicht Ready.

[Lösung erst nach dem Versuch öffnen](solutions/exercise-1.md)

## Kapazitätsrechnung und PDB (25 min)

**Ziel:** Autoscaling und Rollout-Budget bewerten

**Setup:** Papier; vereinfachtes Rechenbeispiel

1. Sechs Pods mit CPU-Request 200m nutzen im Mittel 150m. HPA-Ziel 50 Prozent; idealisierte Rechnung ohne Stabilisierung.
2. Berechne gewünschte Replikate. Prüfe zusätzlich maxSurge 1 und freie Node-Kapazität.
3. Erkläre die Grenzen eines PDB minAvailable 4.

**Erfolgskriterien**

- Rechnerisches HPA-Ziel 9
- Node-Kapazität separat geprüft
- PDB nicht als Schutz vor jedem Ausfall dargestellt

**Hinweis:** desired = ceil(current * currentMetric / targetMetric)

[Lösung erst nach dem Versuch öffnen](solutions/exercise-2.md)
