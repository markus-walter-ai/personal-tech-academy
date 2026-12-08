# 2. Deine erste Anwendung starten

**Zeit:** 20 min · **Unit-ID:** kubernetes-starter-02

[← Cluster erreichen](01-cluster.md) · [Kursstart](../index.md)

Du hast einen betriebsbereiten Lerncluster und den Namespace academy-intro. Jetzt soll eine Anwendung tatsächlich antworten. Wir nehmen einen fertigen NGINX-Webserver als kleinen Ersatz für den späteren Order Service. Der Webserver liefert zunächst nur HTML; wir lernen den Betrieb, nicht die Fachlogik.

## Schritt 1 – Starte eine Instanz

Benutze dieselbe Shell und die Funktion k aus Lektion 1. Prüfe deinen Lerncluster, bevor du schreibende Befehle ausführst.

```bash
k get nodes
k get namespace academy-intro
k -n academy-intro create deployment order-demo --image=nginx:1.28.0-alpine
```

Der Name order-demo ist frei gewählt. Das **Image** ist das bereits gepackte Programm mit Laufzeitabhängigkeiten; es wird bei Bedarf aus einer Registry (einem Image-Speicher) geladen. Ein **Deployment** ist die Beschreibung der gewünschten laufenden Instanzen. Wir haben keine konkrete Maschine ausgewählt und keinen Prozess manuell gestartet.

-n academy-intro begrenzt den Befehl auf unseren Lernbereich. Wenn das Deployment bereits aus deinem Versuch existiert, überspringe create und prüfe es. Der Beispieltag ist bewusst konkret, aber kein unveränderlicher Digest oder Produktions-Sicherheitsempfehlung.

## Schritt 2 – Schau nach, was entstanden ist

```bash
k -n academy-intro rollout status deployment/order-demo --timeout=120s
k -n academy-intro get deployments
k -n academy-intro get pods -o wide
```

Beispielausgaben, Namen, IP und Zeiten variieren:

```text
NAME         READY   UP-TO-DATE   AVAILABLE   AGE
order-demo   1/1     1            1           30s

NAME                          READY   STATUS    RESTARTS   AGE   IP           NODE
order-demo-7d8f6c4b9f-x2abc   1/1     Running   0          30s   10.244.0.5   academy-k8s
```

Das Deployment meldet eine bereite von einer gewünschten Instanz. Der **Pod** ist die kleinste von Kubernetes platzierte Ausführungseinheit. Hier enthält er einen Container, der NGINX ausführt. READY 1/1 beim Pod zählt bereite Container; die NODE-Spalte verrät, wo der Pod platziert wurde.

```mermaid
flowchart TD
    D[Deployment order-demo: 1 Instanz] -. verwaltet indirekt .-> P
    subgraph N[Node]
        P[Pod mit NGINX Container]
    end
```

Das Deployment ist kein laufender Container. Es beschreibt, was laufen soll. Der Pod repräsentiert die konkrete Ausführung. Die gestrichelte Linie abstrahiert die Controller-Kette; diese erklären wir in Lektion 3.

Wenn der Start scheitert, lies die Details:

```bash
k -n academy-intro describe pods -l app=order-demo
```

Suche im Abschnitt Events nach Ursachen. Bei ImagePullBackOff kann das Image nicht geladen werden; überprüfe Netzwerk, Registry oder Tag. Bei Pending können Ressourcen fehlen. Warte nicht endlos und lösche nicht blind Objekte.

## Schritt 3 – Rufe die Anwendung wirklich auf

Der Pod läuft in einem internen Netzwerk. Zum ersten Test öffnen wir bewusst keinen öffentlichen Zugang. Stattdessen richten wir eine temporäre Weiterleitung zu einem Pod ein.

Terminal A:

```bash
k -n academy-intro port-forward --address 127.0.0.1 deployment/order-demo 8080:80
```

Erwartet: Forwarding from 127.0.0.1:8080 -> 80. Der Prozess bleibt im Vordergrund; das ist normal.

Terminal B auf demselben Rechner bzw. im selben Playground:

```bash
curl -i http://127.0.0.1:8080/
```

Beispiel: HTTP/1.1 200 OK und die HTML-Seite mit Welcome to nginx!. Lokal kannst du auch http://127.0.0.1:8080/ im Browser öffnen. Im Remote-Playground ist 127.0.0.1 der Sandbox-Rechner, nicht dein eigener Laptop; deshalb curl dort ausführen. Falls 8080 belegt ist, wähle z. B. 18080 in beiden Befehlen.

```mermaid
flowchart LR
    C[curl Port 8080] --> F[kubectl port-forward]
    F -->|Port 80| P[NGINX im Pod]
```

Port-forward verwendet den Kubernetes-Zugriffspfad und wählt einen Pod des Deployments aus. Es ist kein Load Balancer und kein Produktionszugang. Wenn dieser Pod endet, kann auch die Weiterleitung enden. Ein dauerhafter Kubernetes Service wird später behandelt.

Beende nur die Weiterleitung in Terminal A mit Strg+C. Das Deployment läuft weiter.

## Mini-Check

Was bleibt erhalten, wenn du port-forward beendest? Was bedeutet HTTP 200 im Gegensatz zu Running?

<details>
<summary>Antwort anzeigen</summary>

Deployment und Pod laufen weiter; nur die temporäre Weiterleitung endet. Running beschreibt einen Ausführungszustand, HTTP 200 ist ein beobachteter erfolgreicher Request. Beides sind unterschiedliche Nachweise. Eine erfolgreiche Antwort beweist noch keine fachlich korrekte Anwendung.

</details>

**Erfolg:** Du hast einen Pod gesehen und eine echte HTTP-Antwort erhalten. Behalte Cluster und Namespace für die nächste Lektion.

**[Weiter: Verstehen, skalieren und Ausfall beobachten →](03-explore.md)**

Quellen (geprüft 08.12.2026): [Kubernetes Basics: Deployment](https://kubernetes.io/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/), [Hello Minikube](https://kubernetes.io/docs/tutorials/hello-minikube/), [kubectl port-forward](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/).
