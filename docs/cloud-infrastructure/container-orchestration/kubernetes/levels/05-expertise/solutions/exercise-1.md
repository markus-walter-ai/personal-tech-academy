# Lösung: Enterprise-Plattform entwerfen

Beispiel: getrennte Prod- und Nonprod-Cluster, zusätzlich dedizierte Cluster für untrusted/high-risk Workloads. Managed Control Plane nach Kosten/Compliance prüfen. OIDC und rollenbasierte Zugriffe; pro Workload Identitäten, NetworkPolicy mit geeignetem CNI, signierte Images, GitOps-Freigaben. Beispiel-SLO 99,9 %, RTO 60 min, RPO 15 min ausschließlich als zu validierende Anforderungen. Teste Zone-Ausfall, Restore und fehlerhaften Rollout. Plattformteam betreibt Basissystem, Service-Team Anwendung und SLO.
