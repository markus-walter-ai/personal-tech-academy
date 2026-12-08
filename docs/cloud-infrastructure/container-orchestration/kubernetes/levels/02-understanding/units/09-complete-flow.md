# Der vollständige Weg von Git zur HTTP-Antwort

**Unit-ID:** kubernetes-l2-09-complete-flow · **Zeit:** 25 min

[← Running ist nicht Ready](08-probes.md) · [Kursübersicht](../index.md) · [Abschlussübungen →](../practice.md)

## Lernziel und Vorwissen

Zeichne die gesamte Steuerungs- und Datenkette aus dem Gedächtnis und trenne Ursache, Aktion und Nachweis.

Vorwissen: [Running ist nicht Ready](08-probes.md).

## Ausgangssituation

Wir kennen jetzt die Teile. Wie greifen sie zusammen, wenn wir Order Service v1 mit drei Pods veröffentlichen?

## Ein vollständiges Beispiel

Annahme: Image order-service:v1 existiert in einer Registry. Ein vollständiges Deployment und ein Service sind beschrieben. Der Cluster verfügt über die notwendigen Ressourcen.

```mermaid
sequenceDiagram
    participant U as kubectl
    participant A as API Server
    participant E as etcd
    participant C as Controller
    participant S as Scheduler
    participant K as kubelet
    participant R as Runtime
    U->>A: Deployment und Service anwenden
    A->>E: API Zustand speichern
    A-->>U: API Annahme
    C->>A: ReplicaSet und Pods abgleichen
    S->>A: Ungebundenen Pod an Node binden
    K->>A: Zugewiesenen Pod beobachten
    K->>R: Image und Container starten
    R-->>K: Laufzeitstatus
    K->>A: Status und Bereitschaft melden
    C->>A: Service Endpunkte abgleichen
```

Die Sequenz fasst mehrere unabhängige, asynchrone Regelkreise zusammen. Sie ist keine fest vorgeschriebene synchrone Aufrufkette. Der letzte Schritt ist ein Service-bezogener Controller, nicht notwendigerweise derselbe wie der Deployment Controller.

```mermaid
flowchart LR
    Client -->|Namensaufloesung| DNS
    DNS -->|IP| Client
    Client -->|HTTP| Service[Service Datenebene]
    Service --> A[Order Pod A]
    Service --> B[Order Pod B]
    Service --> C[Order Pod C]
```

Das zweite Diagramm zeigt den fachlichen Datenpfad. Normaler Order-Traffic läuft nicht durch etcd, den Scheduler oder den API Server.

## Status und Fehler auseinanderhalten

| Beobachtung | Nächste Frage |
|---|---|
| API lehnt Manifest ab | Syntax, Berechtigungen, Admission oder API-Version? |
| Pod ungebunden | Passen Requests und Platzierungsregeln? |
| ImagePullBackOff | Existiert das Image und ist die Registry erreichbar? |
| Running, nicht Ready | Welche Readiness-Bedingung ist nicht erfüllt? |
| Service ohne nutzbare Endpunkte | Labels, Selector und Readiness korrekt? |
| HTTP-Aufruf schlägt trotzdem fehl | Netzwerk, Port, Anwendung oder abhängiger Dienst? |

Die Tabelle ist eine Diagnosehilfe, keine eindeutige Fehlerursachenliste. Im Level 3 wird das Prinzip durch ein Lab mit NGINX als einfacher Ersatzanwendung überprüft; in Level 4 vertiefen wir konkrete Störungen.

## Definition of Done

Du kannst den Ablauf ohne Diagramm erklären, danach selbst zeichnen und mindestens zwei Fehler anhand von Evidenz eingrenzen.

## Typische Verständnisfragen

**Wird jeder Request vom Scheduler verteilt?**

Nein. Der Scheduler platziert Pods. Die Service-Datenebene vermittelt Netzwerkverbindungen.

**Wer prüft, ob der Nutzer eine Bestellung erfolgreich abrufen kann?**

Ein fachlicher End-to-End-Test bzw. Monitoring; Pod-Status allein genügt nicht.

**Ist kubectl apply erfolgreich gleich Rollout erfolgreich?**

Nein. API-Annahme, Reconciliation, Bereitschaft und fachliche Funktion sind verschiedene Beobachtungen.

## Mini-Übung und Selbstcheck

Erzähle in fünf Minuten die Geschichte von replicas: 3 bis HTTP 200. Benenne zu jedem Schritt eine mögliche Störung.

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

API validiert/persistiert, Controller erzeugen ReplicaSet/Pods, Scheduler bindet, kubelet/Runtime starten, Readiness und Service-Endpunkte werden aktualisiert, Client löst Namen auf und sendet HTTP. Störungen z. B. unzulässiges Manifest, fehlende Kapazität, Image-Pull-Fehler, Readiness oder falscher Selector. HTTP 200 muss separat beobachtet werden.

</details>

## Merksatz und nächster Schritt

Zeichne die gesamte Steuerungs- und Datenkette aus dem Gedächtnis und trenne Ursache, Aktion und Nachweis. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Jetzt folgt die zusammenhängende Abschlussübung.

[← Running ist nicht Ready](08-probes.md) · [Kursübersicht](../index.md) · [Abschlussübungen →](../practice.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/overview/working-with-objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Kubernetes: concepts/overview/components](https://kubernetes.io/docs/concepts/overview/components/)
- [Kubernetes: concepts/architecture/controller](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Kubernetes: concepts/services-networking/service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Kubernetes: concepts/workloads/pods/probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
