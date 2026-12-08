# Kubernetes – Level 1: Was ist Kubernetes und wie funktioniert es?

Kubernetes ist eine Plattform, die containerisierte Anwendungen auf einem oder mehreren Rechnern ausführt und ihren gewünschten Betriebszustand überwacht. Du beschreibst beispielsweise, dass deine Bestell-API dreimal laufen soll. Kubernetes entscheidet, wo die Instanzen gestartet werden, und versucht, fehlende Instanzen zu ersetzen. Andere Anwendungen erhalten einen stabilen Netzwerkzugang, obwohl einzelne Instanzen ausgetauscht werden können.

In diesem Kapitel entwickeln wir genau dieses Modell von einer einzelnen Anwendung bis zu einem kleinen Cluster. Du kannst den gesamten Text von oben nach unten lesen, ohne andere Seiten öffnen oder Software installieren zu müssen. Voraussetzung ist lediglich allgemeines Entwicklerwissen. Plane ungefähr 35–45 Minuten zum Lesen und für die Denkaufgaben ein; praktische Übungen kannst du später anschließen.

## 1. Welches Problem wollen wir lösen?

Stell dir vor, du entwickelst einen Python Order Service. Er bietet eine REST-API an und hört auf Port 8000. Ein Client ruft GET /orders/42 auf und erhält die Daten einer Bestellung. Zunächst läuft die Anwendung auf einem einzigen Linux-Server.

```mermaid
flowchart LR
    Client -->|HTTP Anfrage| A[Server A: Order Service]
    A -->|HTTP Antwort| Client
```

Der Server führt den Python-Prozess aus; die Pfeile zeigen Anfrage und Antwort. Für eine kleine interne Anwendung kann das vollkommen ausreichen. Ein Dienstmanager wie systemd kann den Prozess beim Booten starten und bei einem Absturz erneut starten. Dafür brauchst du noch kein Kubernetes.

Nun wächst die Anwendung. Du möchtest gleichzeitig mehr Anfragen bearbeiten, neue Versionen veröffentlichen und einen Rechnerausfall überstehen. Deshalb betreibst du mehrere **Instanzen** derselben Anwendung, also mehrere unabhängig laufende Kopien. Damit der Client nicht alle Adressen kennen muss, setzt du einen Load Balancer davor: eine Komponente, die Verbindungen oder Anfragen auf verfügbare Instanzen verteilt.

```mermaid
flowchart TD
    Client --> LB[Load Balancer]
    LB --> A[Server A: Order Service]
    LB --> B[Server B: Order Service]
    LB --> C[Server C: Order Service]
```

Die Pfeile zeigen die möglichen Wege einer Anfrage. Eine Anfrage wird nicht automatisch an alle drei Instanzen gesendet. Unter der vereinfachten Annahme, dass jede Instanz 100 Requests pro Sekunde bearbeiten kann, haben drei Instanzen insgesamt 300 Requests/s Kapazität. Fällt eine aus, bleiben rechnerisch 200. Bei 240 Requests/s wäre das bereits zu wenig. In der Realität können gemeinsame Datenbanken oder Netzwerkengpässe die Kapazität zusätzlich begrenzen.

Mit mehreren Servern entstehen neue Betriebsaufgaben. Jemand muss:

- die Anwendung auf die Rechner verteilen,
- genügend Instanzen starten und deren Zustand beobachten,
- beim Ausfall einer Instanz Ersatz bereitstellen,
- freie Kapazitäten auf Rechnern finden,
- Netzwerkziele aktuell halten und Softwareversionen austauschen.

**Orchestrierung** bedeutet in diesem Zusammenhang, diese Aufgaben koordiniert zu automatisieren. Kubernetes ist ein System für genau diese Art von Orchestrierung. Es ist nicht die einzige mögliche Lösung und ersetzt keine gute Anwendungsarchitektur.

## 2. Wie kommt meine Anwendung überhaupt in einen Cluster?

Bevor Kubernetes die Anwendung ausführen kann, benötigt es eine einheitliche Beschreibung, was ausgeführt werden soll. In unserem Beispiel müssen auf unterschiedlichen Rechnern dieselbe Python-Version, dieselben Bibliotheken und derselbe Anwendungscode verfügbar sein.

Ein **Container-Image** bündelt das Dateisystem und die Startinformationen einer Anwendung. Wir bauen beispielsweise ein Image order-service:v1. Eine **Registry** speichert das Image, damit andere Rechner es abrufen können. Eine **Container Runtime** (etwa containerd) erzeugt und startet daraus Container. Ein Container ist die isolierte Ausführungsumgebung eines oder mehrerer Prozesse, nicht bloß eine Datei.

```mermaid
flowchart LR
    Code[Python Code] -->|Build| Image[Image]
    Image -->|Upload| Registry
    Registry -->|Download| Runtime
    Runtime -->|Start| Container[Order Service im Container]
```

Der Weg vom Code zum Image ist der Build. Der Weg vom Image zum laufenden Container ist die Ausführung. Das sind getrennte Schritte, die zu unterschiedlichen Zeiten und auf unterschiedlichen Rechnern stattfinden können.

Was ist der Unterschied zwischen Docker und Kubernetes? Docker kann Images bauen und Container ausführen. Kubernetes entscheidet auf einer höheren Ebene, welche Ausführungen in einem Cluster benötigt werden; dafür nutzt es kompatible Container Runtimes. Kubernetes baut unsere Python-Anwendung nicht automatisch und benötigt Docker Engine nicht zwingend als Runtime.

Container lösen damit die Paketierungsfrage. Aber wer entscheidet, auf welchem Rechner die drei Container laufen, und wer ersetzt sie bei einem Ausfall? Dazu betrachten wir den Cluster.

## 3. Cluster, Node und Pod: Wo läuft meine Anwendung?

Ein **Cluster** ist die gesamte Kubernetes-Umgebung aus Steuerung und registrierten Rechnern. Ein **Node** ist ein Rechner innerhalb dieser Umgebung, häufig eine virtuelle Maschine. Kubernetes kennt dessen Ressourcen und Zustand. Die **Control Plane** bezeichnet die Komponenten, die den Cluster verwalten; Worker Nodes stellen Ausführungsressourcen bereit. In einer Lernumgebung können beide Rollen auf demselben Rechner liegen.

Kubernetes startet Container nicht als einzeln planbare Objekte. Stattdessen beschreibt es **Pods**. Ein Pod ist eine Ausführungseinheit, die einem Node zugeordnet wird. In der einfachsten Form enthält er genau einen Container. Mehrere eng zusammengehörige Container können einen Pod teilen; sie verwenden dann u. a. denselben Netzwerk-Namensraum und können über localhost kommunizieren.

```mermaid
flowchart TD
    CP[Control Plane]
    subgraph A[Node A]
      P1[Pod 1: Order Container]
      P2[Pod 2: Order Container]
    end
    subgraph B[Node B]
      P3[Pod 3: Order Container]
    end
    CP -. verwaltet .-> P1
    CP -. verwaltet .-> P2
    CP -. verwaltet .-> P3
```

Die äußeren Kästen stellen Rechner dar. Darin liegen die drei Pods mit je einem Order-Service-Container. Die gestrichelten Pfeile beschreiben Verwaltung, nicht den HTTP-Datenverkehr.

Warum braucht man Pods, wenn Container bereits existieren? Kubernetes braucht eine Einheit, die es gemeinsam platzieren und verwalten kann. So kann neben einer Anwendung bei Bedarf ein eng gekoppelter Hilfscontainer laufen. Drei unabhängig skalierbare Instanzen unseres Order Service gehören hingegen in drei Pods.

Ein Pod ist austauschbar. Wenn er ersetzt wird, entsteht normalerweise ein neues Pod-Objekt mit eigener Identität. Seine IP-Adresse kann sich ändern. Eine Bestellung, die nur im Arbeitsspeicher einer Instanz liegt, wird dadurch nicht gerettet. Dauerhafte Anwendungsdaten brauchen eine eigene Speicher- und Wiederherstellungsstrategie.

**Verständnischeck:** Drei Pods enthalten jeweils einen Order-Container; einer davon enthält zusätzlich einen Hilfscontainer. Wie viele Nodes, Pods und Container zeigt das Modell, wenn diese drei Pods wie oben verteilt sind?

<details>
<summary>Antwort anzeigen</summary>

Zwei Worker Nodes, drei Pods und vier Anwendungs-/Hilfscontainer. Die Control Plane kann auf zusätzlichen Rechnern oder auf einem der Nodes laufen; dazu gibt das Diagramm keine genaue Anzahl an.

</details>

## 4. Wer stellt sicher, dass immer drei Instanzen laufen?

Wir könnten für jeden Start einen Befehl ausführen: Starte auf Node A einen Container, auf Node B einen weiteren. Ein solcher imperativer Ansatz beschreibt Aktionen. Wenn später etwas ausfällt, müssen wir erneut entscheiden, welche Aktion nötig ist.

Kubernetes arbeitet überwiegend mit deklarativer Konfiguration. Du formulierst den **Desired State** (Sollzustand), etwa: drei Instanzen von order-service:v1 sollen laufen. Der **Actual State** ist der beobachtete Zustand. **Controller** sind Regelkreise, die Abweichungen erkennen und Änderungen veranlassen. Dieser wiederholte Soll-Ist-Abgleich heißt **Reconciliation**.

```mermaid
flowchart LR
    S[Soll 3 Pods] --> C[Controller]
    I[Beobachtet 2 Pods] --> C
    C -->|Ersatz anfordern| P[Neuer Pod]
    P -->|Erneut beobachten| C
```

Das Diagramm ist eine Vereinfachung: Der Controller erzeugt nicht eigenhändig den Python-Prozess, sondern veranlasst die Erstellung eines Pod-Objekts. Weitere Komponenten wählen einen Rechner und führen dessen Container aus. Wie diese zusammenarbeiten, betrachten wir auf Level 2.

Um den Sollzustand einer austauschbaren Anwendung festzulegen, verwenden wir ein **Deployment**. Es verwaltet die gewünschte Anzahl und die Vorlage der Pods sowie den kontrollierten Austausch bei neuen Versionen. Dazu nutzt es ein **ReplicaSet**, das passende Pods in der geforderten Anzahl hält.

```mermaid
flowchart TD
    D[Deployment: Version v1 und 3 Replikate] --> R[ReplicaSet: 3 Pods]
    R --> P1[Pod 1]
    R --> P2[Pod 2]
    R --> P3[Pod 3]
```

Die Pfeile stehen für Verwaltungsbeziehungen. Ein Deployment ist kein laufender Container. Ein ReplicaSet ist ebenfalls ein Verwaltungsobjekt. Die eigentliche Anwendung läuft in den Pods.

Wenn du einen Pod löschst, bleibt die gewünschte Anzahl im Deployment unverändert. Der zuständige Regelkreis kann deshalb ein Ersatzobjekt anlegen. Wenn jedoch der Cluster keine freien Ressourcen hat oder das Image fehlerhaft ist, gelingt die gewünschte Wiederherstellung möglicherweise nicht.

### Wie beschreibe ich den Sollzustand?

Kubernetes bietet eine API für Verwaltungsobjekte. Eine YAML-Datei, ein sogenanntes Manifest, kann die gewünschte Konfiguration beschreiben. Das folgende Beispiel ist bewusst ein vollständiges Deployment für einen einfachen NGINX-Webserver als Ersatz für unseren späteren Order Service. Es ist ein Lesebeispiel; du musst es jetzt nicht ausführen.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-demo
spec:
  replicas: 3
  selector:
    matchLabels:
      app: order-demo
  template:
    metadata:
      labels:
        app: order-demo
    spec:
      containers:
        - name: web
          image: nginx:1.28.0-alpine
          ports:
            - containerPort: 80
```

Das Feld kind legt den Objekttyp fest. replicas beschreibt die gewünschte Anzahl. template ist die Vorlage für jeden Pod: hier ein Container mit einem bereits verfügbaren NGINX-Image. Labels sind Schlüssel-Wert-Markierungen; der Selector benennt, welche Pods zum Deployment passen. Beide verwenden app: order-demo. Das Feld containerPort dokumentiert den beabsichtigten Containerport; es öffnet ihn nicht automatisch nach außen.

Das Kommandozeilenprogramm kubectl übermittelt solche Beschreibungen an die Kubernetes API. Eine erfolgreiche API-Antwort sagt noch nicht, dass die drei Pods schon bereit sind. Kubernetes muss die Absicht erst umsetzen.

## 5. Wie erreichen andere Anwendungen meine Pods?

Unser Order Service läuft jetzt dreimal. Jeder Pod besitzt eine Netzwerkadresse. Wenn ein Pod ersetzt wird, kann er aber eine andere IP erhalten. Es wäre unpraktisch, alle Clients ständig über neue Adressen zu informieren.

Ein Kubernetes **Service** löst das Problem der stabilen Erreichbarkeit. Er ist eine Beschreibung eines Netzwerkzugangs für passende Pods. Im üblichen internen Fall (ClusterIP) bekommt der Service eine stabile virtuelle IP und einen DNS-Namen; die Netzwerkimplementierung vermittelt Verbindungen an geeignete Backends. Ein Backend ist hier ein Pod, der die Anfrage bearbeiten kann.

```mermaid
flowchart TD
    Client[Anderer Dienst] -->|order-demo:80| S[Service]
    S --> P1[Pod 1: Port 80]
    S --> P2[Pod 2: Port 80]
    S --> P3[Pod 3: Port 80]
    D[Deployment] -. verwaltet indirekt .-> P1
    D -. verwaltet indirekt .-> P2
    D -. verwaltet indirekt .-> P3
```

Die durchgezogenen Pfeile zeigen den Netzwerkverkehr. Die gestrichelten Pfeile zeigen die Verwaltung der Instanzen. Deployment und Service lösen verschiedene Probleme und sind nicht dasselbe Objekt.

Der Service findet die passenden Pods normalerweise über Labels und einen Selector. Wechselt ein Pod, werden die Backend-Informationen entsprechend aktualisiert. Ein Service erzeugt selbst keine Pods. Er ist auch nicht automatisch ein öffentlicher HTTP-Endpunkt im Internet.

Für unsere Python-API wäre beispielsweise ein interner Service-Port 80 denkbar, der an den Anwendungsport 8000 weiterleitet. Beim NGINX-Lernbeispiel verwenden wir dagegen Port 80 für beide. Der Unterschied ist ausdrücklich gewollt: NGINX ist nur die erste, unkomplizierte Testanwendung.

**Verständnischeck:** Die Anwendung wird auf drei Pods skaliert, aber der Service-Selector enthält eine falsche Markierung. Alle Pods laufen. Können Clients daraus auf eine funktionierende API schließen?

<details>
<summary>Antwort anzeigen</summary>

Nein. Das Deployment kann seine gewünschte Replikatszahl erreichen, während der Service keine passenden Backends findet. Ausführung und Erreichbarkeit müssen getrennt geprüft werden.

</details>

## 6. Was passiert bei Fehlern und neuen Versionen?

Betrachte drei unterschiedliche Ereignisse:

| Ereignis | Erwartetes Verhalten | Grenze |
|---|---|---|
| Prozess stürzt ab | Der Container kann im vorhandenen Pod neu gestartet werden | Der Fehler im Code bleibt möglicherweise bestehen |
| Ein verwalteter Pod geht verloren | Der ReplicaSet-Regelkreis kann ein Ersatzobjekt anlegen | Kapazität, Netzwerk und Image müssen verfügbar sein |
| Neue Image-Version wird konfiguriert | Das Deployment kann alte Pods schrittweise gegen neue austauschen | Fehlerhafte Software oder inkompatible Datenmigrationen werden dadurch nicht automatisch sicher |

Eine **Readiness Probe** ist eine konfigurierte Prüfung, ob eine Anwendung bereit ist, reguläre Anfragen anzunehmen. Ein laufender Prozess muss nicht schon bereit sein. Eine **Liveness Probe** kann dagegen einen Container-Neustart auslösen, wenn die Anwendung nicht mehr funktioniert. Diese beiden Aufgaben sind verschieden; die Details folgen in Level 2.

Ein **Rollout** ist die Einführung einer neuen Version. Bei einem schrittweisen Rollout können alte und neue Pods zeitweise parallel existieren. Ein **Rollback** nimmt eine Deployment-Revision zurück, aber beispielsweise keine irreversible Datenbankmigration.

Drei Pods auf einem einzigen Minikube-Node sind keine Hochverfügbarkeit bei Rechnerausfall. Für echte Ausfallsicherheit braucht es geeignete Rechnerverteilung, genügend Kapazität, funktionierende Datenhaltung und passende Betriebsmaßnahmen. Kubernetes unterstützt diese Arbeit, erledigt sie nicht automatisch vollständig.

## 7. Wann würde ich Kubernetes einsetzen?

Für eine einzelne kleine REST-API kann eine VM mit einem Dienstmanager oder eine verwaltete Containerplattform wirtschaftlicher sein. Eine statische Webseite wie diese Academy braucht in der Regel nur statisches Hosting. Kubernetes wird interessant, wenn mehrere Anwendungen einheitlich betrieben werden sollen und der Nutzen gemeinsamer Deployment-, Netzwerk- und Betriebsmechanismen den zusätzlichen Aufwand rechtfertigt.

Kubernetes ist also weder ein Cloud-Anbieter noch ein Build-System, noch eine Programmiersprache. Es kann in einem eigenen Rechenzentrum, auf virtuellen Maschinen oder als verwalteter Cloud-Dienst betrieben werden. CI/CD (Continuous Integration und Continuous Delivery) baut, testet und liefert Software; Kubernetes koordiniert die Ausführung der bereitgestellten Anwendungen.

## 8. Das gesamte Modell auf einen Blick

```mermaid
flowchart TD
    Code -->|Build| Image
    Image -->|Runtime verwendet Image| Pods[Order Pods auf Nodes]
    Config[Deployment Sollzustand] -. Controller .-> Pods
    Client --> Service
    Service --> Pods
```

Drei Fragen bilden das mentale Modell: **Was wird ausgeführt?** Ein Image im Container eines Pods. **Wie viele Instanzen sollen existieren?** Das Deployment beschreibt die Absicht, Controller gleichen sie ab. **Wie erreicht man die Instanzen?** Ein Service bietet einen stabilen Netzwerkzugang.

## 9. Prüfe, ob du das Grundprinzip verstanden hast

Versuche zunächst ohne Nachlesen zu antworten.

1. Warum reicht ein Container-Image nicht aus, um drei Rechner automatisch zu verwalten?
2. Was unterscheidet einen Node, einen Pod und einen Container?
3. Was passiert, wenn bei drei gewünschten Pods einer gelöscht wird?
4. Warum braucht eine Backend-Anwendung meist sowohl ein Deployment als auch einen Service?
5. Warum ist eine Anwendung auf drei Pods nicht automatisch hochverfügbar?

<details>
<summary>Musterantworten anzeigen</summary>

1. Das Image beschreibt die Anwendung, nicht deren Platzierung, Anzahl oder Wiederherstellung.
2. Der Node stellt Ausführungsressourcen bereit; ein Pod ist die planbare Einheit; ein Container führt Prozesse isoliert aus.
3. Der zuständige Controller stellt fest, dass ein Ersatz benötigt wird. Die Erstellung und erfolgreiche Ausführung hängen von weiteren Komponenten und Ressourcen ab.
4. Das Deployment verwaltet die gewünschte Ausführung; der Service stellt einen stabilen Zugriffspunkt bereit.
5. Die Pods können gemeinsame Ausfallgrenzen, Abhängigkeiten oder Kapazitätsengpässe haben. Die tatsächliche Nutzerverfügbarkeit muss überprüft werden.

</details>

Du hast Level 1 verstanden, wenn du diese Zusammenhänge in eigenen Worten erklären und einen geeigneten sowie einen ungeeigneten Kubernetes-Einsatzfall begründen kannst. Eine praktische Kompetenzbewertung erfolgt gesondert.

## Weiterlernen und optionale Vertiefung

- [Praxis: einen echten Cluster erreichen und eine Anwendung starten](../../course/01-cluster.md)
- [Praktische Abschlussübung](practice.md) · [Interviewfragen](interview.md) · [Wissensprüfung](quiz.md)
- [Level 2: interne Architektur verstehen](../02-understanding/index.md)

Die folgenden Einzelseiten sind zusätzliche Vertiefungen, nicht notwendige Schritte, um den vorstehenden Text zu verstehen: [Prozess und Server](units/01-one-server.md), [mehrere Instanzen](units/02-many-instances.md), [Container](units/03-containers.md), [Cluster und Pods](units/04-cluster-pods.md), [Sollzustand](units/05-desired-state.md), [Plattformwahl](units/06-choose-platform.md). Sie enthalten zusätzliche Beispiele und Mini-Checks. Das bisherige ausführliche Lernprogramm bleibt damit erreichbar; die 35–45 Minuten beziehen sich auf diesen zusammenhängenden Lesepfad, nicht auf alle Vertiefungen.

## Quellen

Geprüft am 08.12.2026: [Kubernetes Overview](https://kubernetes.io/docs/concepts/overview/), [Pods](https://kubernetes.io/docs/concepts/workloads/pods/), [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [Services](https://kubernetes.io/docs/concepts/services-networking/service/), [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/). Diagramme, Zahlen und Szenarien sind eigene didaktische Modelle; das Manifest wurde nicht in einem Cluster ausgeführt.
