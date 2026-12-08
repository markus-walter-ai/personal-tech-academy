# Lösung: Incident 503 nach Rollout

Zuerst SLO und Rollout-Zeitpunkt, dann rollout status, describe pods, logs, EndpointSlices. Readiness-Fehler kann alle Backends ausschließen. Bei belegtem Regressionszusammenhang Rollback, Readiness/HTTP-Fehlerquote nachprüfen und anschließend Ursache beheben. Keine blinden Restarts.
