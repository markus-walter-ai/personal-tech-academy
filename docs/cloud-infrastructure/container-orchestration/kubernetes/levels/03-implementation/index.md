# Kubernetes – Level 3: Implementation

## Messbare Lernziele
- Einen stateless HTTP-Dienst deklarativ bereitstellen und überprüfen.
- Service, Labels, Probes, Requests/Limits sowie Rollout erklären und anwenden.
- Fehlerhafte Änderungen kontrolliert rückgängig machen.

## Voraussetzungen
Levels 1–2, YAML und Shell. Ein isolierter Wegwerfcluster (kind oder vergleichbarer Playground); keine produktiven Credentials.

## Theorie
Manifeste enthalten apiVersion, kind, metadata und spec. Ein Deployment verbindet seinen Selector mit Pod-Labels; der Service selektiert diese Labels unabhängig. Requests steuern insbesondere Scheduling, Limits begrenzen Nutzung. Readiness hält nicht bereite Pods aus regulärem Service-Traffic; Liveness kann einen Container neu starten. Startup kann beide bis zum erfolgreichen Start verzögern.

## Praxisbeispiel
Die [Lab-Dateien](../../lab/README.md) enthalten ein Deployment mit zwei Replikaten, eine ClusterIP-Service-Ressource und ein Prüfskript. NGINX dient als bewusst einfacher HTTP-Dienst, nicht als Produktions-Blueprint.

```bash
kubectl --context kind-academy-k8s -n academy-lab get deploy,pod,svc
kubectl --context kind-academy-k8s -n academy-lab rollout status deploy/academy-web --timeout=120s
kubectl --context kind-academy-k8s -n academy-lab get endpointslices -l kubernetes.io/service-name=academy-web
```

Das Lab erstellt seinen eigenen Kontext und Namespace. Das Prüfskript führt einen HTTP-Request aus einem Client-Pod aus und überprüft das Ergebnis. Es demonstriert Skalierung und Wiederherstellung, keine produktive Hochverfügbarkeit.

## Architektur und Trade-offs
```mermaid
flowchart LR
    M[Manifest] --> API[API Server]
    API --> D[Deployment]
    D --> R[ReplicaSet]
    R --> P[Pods]
    Client --> S[ClusterIP Service]
    S --> P
```

Rolling Updates erlauben vorübergehend alte und neue Versionen parallel. Kompatible Datenbankmigrationen, ausreichende Kapazität und aussagekräftige Readiness sind trotzdem erforderlich. Secrets nicht in Git schreiben; Base64 ist keine Verschlüsselung.

## Fehlerbilder
ImagePullBackOff: Registry, Image-Referenz und Events prüfen. CrashLoopBackOff: Logs, vorherige Instanz und Exit-Grund prüfen. Keine Backends: Labels, Selector und Readiness prüfen. Änderungen zuerst im Wegwerfcluster testen.

## Definition of Done
Lab ausführen, erfolgreiche HTTP-Antwort, Replikatskalierung und Wiederherstellung belegen; Manifestfelder selbst erklären. Eine grüne CI allein beweist noch nicht, dass du den Ablauf verstanden hast.

## Praktische Übungen

[Aufgaben](practice.md) – Bearbeite zuerst die Aufgaben; Lösungen sind getrennt.

## Interviewfragen und Wissensprüfung

[Interviewfragen](interview.md) · [Wissensprüfung](quiz.md). Beantworte Fragen ohne Hilfsmittel, vergleiche anschließend mit der Rubrik.

## Quellen und Versionsstand

Primärquellen, am 08.12.2026 recherchiert; Beispiele verwenden etablierte Kubernetes APIs (`v1`, `apps/v1`). Kein Anspruch auf eine bestimmte Cluster-Version; Versionskompatibilität und aktuelle Sicherheitshinweise vor Produktion prüfen.

- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [kind Quick Start](https://kind.sigs.k8s.io/docs/user/quick-start)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
