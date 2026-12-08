# Lösung: Kapazitätsrechnung und PDB

150/200=75 %. ceil(6*75/50)=9. Zusätzliche Pods brauchen Scheduling-Kapazität; ein Rollout mit Surge kann weitere Kapazität benötigen. Reale HPA-Regeln berücksichtigen Toleranzen, fehlende Metriken und Stabilisierung. PDB begrenzt bestimmte freiwillige Evictions, nicht direkte Pod-Löschungen oder Node-Ausfälle.
