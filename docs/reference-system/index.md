# Reference System – Order Service

Dies ist ein **fiktives** Enterprise-Backend, kein System eines realen Arbeitgebers. Es entwickelt sich über die Academy hinweg. Du musst nicht alle Bausteine kennen, um anzufangen.

## Phase A – Eine Anwendung
Ein Client (z. B. eine Web-App) sendet eine HTTP-Anfrage an den Order Service, eine Python-API. API bedeutet Application Programming Interface: eine definierte Schnittstelle. HTTP ist das Protokoll für Anfrage/Antwort. Der Service verarbeitet Bestellungen. Für die ersten Lektionen verwenden wir nur einen lesenden Beispielendpunkt: GET /health liefert HTTP 200, wenn der Prozess gesund ist; GET /orders/42 liefert eine fiktive Bestellung. Keine realen Daten.

```mermaid
flowchart LR
    Client -->|HTTP Anfrage| Order[Order Service]
    Order -->|HTTP Antwort| Client
```

Der Pfeil Client → Order ist eine Anfrage, der Rückpfeil die Antwort. In frühen Beispielen ist die Antwort fest vorgegeben; echte Persistenz folgt später.

## Phase B – Mehrere Instanzen
Drei gleichartige Order-Service-Prozesse auf zwei oder mehr Rechnern. Beispielannahme: jeder Prozess bearbeitet unter Testbedingungen 100 Anfragen/s. Das ist keine echte Messung. Ein stabiler Netzwerkzugriff verteilt Verbindungen auf verfügbare Instanzen. Ein Ausfall soll erkannt und Ersatz gestartet werden. Zielwerte sind didaktische Annahmen, keine Produktionsgarantien.

## Phase C – Kubernetes
Ein Container-Image verpackt die Anwendung. Ein Deployment beschreibt drei Pods mit demselben Image; ein Service bietet einen stabilen Namen und Port. Die Beispielanwendung hört auf Port 8000, der interne Service auf Port 80. Das vorhandene Level-3-Lab verwendet aus Gründen der Einfachheit NGINX auf Port 80 als HTTP-Ersatz, nicht die tatsächliche Python-App. [Geführter Kubernetes-Kurs](../cloud-infrastructure/container-orchestration/kubernetes/levels/01-understand/index.md).

## Phase D – Geplante Weiterentwicklung
```mermaid
flowchart LR
    Client --> Gateway[API Gateway]
    Gateway --> Order[Order Service]
    Order --> DB[(PostgreSQL)]
    Order --> Queue[Message Queue]
    Gateway -. Identitaet .-> ID[Identity Provider]
    Order -. Telemetrie .-> Obs[Observability]
```

Diese Zielarchitektur ist noch nicht implementiert. Ein Gateway vermittelt Requests; PostgreSQL speichert Bestellungen dauerhaft; eine Queue puffert Nachrichten; ein Identity Provider stellt Identitätsfunktionen bereit; Observability macht das Systemverhalten über Logs, Metriken und Traces nachvollziehbar. Diese Begriffe werden in zukünftigen Kursen im Detail eingeführt.

| Technologie | Geplanter Lernbedarf |
|---|---|
| FastAPI / PostgreSQL | API implementieren, Daten konsistent speichern |
| Container / Kubernetes | Paketieren, starten, skalieren, ausrollen |
| OAuth / OIDC | Zugriff und Identität absichern |
| Terraform / CI/CD | Infrastruktur und Delivery reproduzierbar machen |
| OpenTelemetry / Monitoring | Fehler und Latenz nachvollziehen |
| Incident Management | Störungen diagnostizieren und beheben |

## Konventionen
Verwende order-service, drei Replikate, App-Port 8000 und Service-Port 80 in konzeptionellen Beispielen. IPs, Lastwerte und Zustände sind illustrative Daten. Kein realer Cluster ist vorausgesetzt; keine Secrets oder persönlichen Lerninformationen. Jede neue Phase wird eingeführt, nicht stillschweigend vorausgesetzt.
