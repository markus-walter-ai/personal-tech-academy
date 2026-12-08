# 1. Deinen ersten Kubernetes-Cluster erreichen

**Zeit:** 15–30 min, ggf. zusätzliche Installationszeit · **Unit-ID:** kubernetes-starter-01

[← Kursstart](../index.md)

Du hast eine Backend-Anwendung, die später auf mehreren Rechnern laufen soll. Kubernetes übernimmt einen Teil der Koordination. Heute brauchst du zunächst nur einen funktionierenden Zugang zu Kubernetes. Danach wirst du einen echten Dienst starten.

## Schritt 1 – Wähle eine Umgebung

**Ohne Installation:** Öffne den [Kubernetes Playground von Killercoda](https://killercoda.com/playgrounds/scenario/kubernetes). Dort läuft bereits ein isolierter Testcluster. Keine Unternehmenszugänge oder echte Daten verwenden. Sitzungen sind zeitlich begrenzt; halte für alle drei Lektionen dieselbe Sitzung offen. Falls sie abläuft, starte neu und wiederhole die Einrichtung.

**Lokal unter Linux:** Wenn du selbst einen Cluster betreiben möchtest, nutze Minikube. Minikube erstellt eine kleine Kubernetes-Umgebung auf deinem Rechner. Es braucht darunter einen Container- oder VM-Treiber; Minikube allein reicht nicht.

Falls du die Browser-Variante nutzt, springe direkt zu Schritt 3.

## Schritt 2 – Lokale Einrichtung (nur Minikube)

Prüfe zunächst, was bereits installiert ist:

```bash
uname -m
minikube version
docker version
```

Auf einem x86-64-Linux-System kannst du fehlendes Minikube nach der [offiziellen Installationsanleitung](https://minikube.sigs.k8s.io/docs/start/) installieren. Wähle dort die richtige Architektur; ein bestehendes Minikube musst du nicht neu installieren.

Docker muss ebenfalls installiert und der Daemon erreichbar sein. Auf Debian-/Ubuntu-basierten Lernrechnern ist das Distributionspaket docker.io eine mögliche Option, sofern nicht bereits eine andere Docker-Installation besteht:

```bash
sudo apt update
sudo apt install docker.io
sudo systemctl start docker
```

Nur auf deinem privaten Lernsystem ausführen. Docker nicht parallel in verschiedenen Paketvarianten installieren. Wenn die Distribution das Paket nicht anbietet, nutze die passende Installationsanleitung der Distribution.

Wenn Docker läuft, aber dein Nutzer keine Berechtigung besitzt, prüfe die [Docker-Hinweise für Linux](https://docs.docker.com/engine/install/linux-postinstall/). Die Docker-Gruppe gewährt praktisch Root-Rechte; eine dauerhafte Mitgliedschaft ist eine bewusste Sicherheitsentscheidung. Alternativ nutze den Browser-Playground. Minikube nicht als root starten.

Starte ein eigenes Lernprofil (kein bestehendes Projekt überschreiben):

```bash
minikube start -p academy-k8s --driver=docker
minikube status -p academy-k8s
```

Beispielausgabe nach erfolgreichem Start:

```text
academy-k8s
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

Die Namen können je nach Version abweichen. Die wichtigen Komponenten müssen bereit sein.

**Wenn etwas nicht klappt**

| Meldung | Was bedeutet das? | Nächster Schritt |
|---|---|---|
| DRV_NOT_DETECTED | Kein verwendbarer Treiber gefunden | Docker installieren und Erreichbarkeit mit docker version prüfen |
| Cannot connect to the Docker daemon | Dienst gestoppt oder falscher Docker-Kontext | systemctl status docker; Docker-Kontext prüfen |
| Permission denied am Docker-Socket | Fehlende Berechtigung | Offizielle Linux-Postinstall-Anleitung prüfen, nicht sudo minikube verwenden |
| dpkg was interrupted | Paketinstallation wurde unterbrochen | Auf dem eigenen Rechner sudo dpkg --configure -a ausführen; bei Fehler stoppen und Ausgabe prüfen |
| Zu wenig RAM/CPU | Rechner kann Cluster nicht ausreichend versorgen | Ressourcen prüfen oder Playground verwenden |

Du musst Installationsprobleme nicht erst lösen, um Kubernetes zu lernen. Wechsle bei Bedarf zum Playground.

## Schritt 3 – Sprich mit Kubernetes

Das Programm **kubectl** ist dein Kommandozeilenclient. Es schickt Verwaltungsanfragen an die Kubernetes API. Damit alle folgenden Befehle ausdrücklich nur deinen Lerncluster ansprechen, richten wir eine kurze Shell-Funktion namens k ein. Sie gilt nur im aktuellen Terminal.

Für Minikube:

```bash
k() { minikube -p academy-k8s kubectl -- --context=academy-k8s "$@"; }
```

Minikube kann dabei die passende kubectl-Version beziehen; du brauchst nicht zusätzlich kubectl zu installieren.

Für den Browser-Playground (ausschließlich im Terminal der neu gestarteten Sandbox):

```bash
kubectl config current-context
LAB_CONTEXT="$(kubectl config current-context)"
k() { kubectl --context="$LAB_CONTEXT" "$@"; }
```

Führe nun in derselben Shell aus:

```bash
k get nodes
```

Beispielausgabe für Minikube:

```text
NAME          STATUS   ROLES           AGE   VERSION
academy-k8s   Ready    control-plane   2m    v1.xx.x
```

Ein Playground kann mehrere Nodes anzeigen. VERSION und AGE unterscheiden sich. Entscheidend ist Ready. Wenn der Befehl fehlschlägt oder du keinen bereiten Node siehst, noch keine Anwendung erstellen.

## Was hast du gerade gesehen?

Ein **Cluster** ist die gesamte Kubernetes-Umgebung. Ein **Node** ist ein Rechner, den diese Umgebung kennt und auf dem sie Workloads (Anwendungen oder andere Prozesse) ausführen kann. **Control Plane** bezeichnet die Steuerung. Im lokalen Minikube-Lab liegen Steuerung und Workload-Ausführung typischerweise auf einem Node; in Firmen sind sie oft getrennt.

```mermaid
flowchart LR
    T[Dein Terminal] -->|kubectl Anfrage| A[Kubernetes API]
    A -. verwalteter Rechner .-> N[Node]
```

Der durchgezogene Pfeil bedeutet eine Verwaltungsanfrage. Die gestrichelte Verbindung zeigt, dass die API Informationen über den Rechner bereitstellt; kubectl meldet sich nicht per SSH am Node an.

## Schritt 4 – Schaffe einen eigenen Arbeitsbereich

Ein **Namespace** ist ein logischer Namensbereich für viele Kubernetes-Objekte, kein eigener Rechner und keine vollständige Sicherheitsgrenze.

```bash
k create namespace academy-intro
k get namespace academy-intro
```

Erwartet: academy-intro mit Status Active. Falls der Namespace bereits existiert, nur weiterverwenden, wenn er sicher aus deinem eigenen früheren Versuch stammt; andernfalls einen frischen Lerncluster verwenden.

## Mini-Check

Was unterscheidet Minikube, kubectl und Kubernetes? Warum zeigt der Cluster möglicherweise nur einen Node?

<details>
<summary>Antwort anzeigen</summary>

Minikube richtet eine Lernumgebung ein. kubectl ist der Client für Verwaltungsanfragen. Kubernetes ist das System, das die Anwendungen verwaltet. Ein einzelner Node reicht, um die Grundmechanismen zu lernen, simuliert aber keine echte Verteilung über mehrere Rechner.

</details>

**Erfolg:** k get nodes zeigt einen bereiten Node, academy-intro ist Active. Behalte das Terminal offen. In einer neuen Shell musst du die Funktion k erneut definieren.

**[Weiter: Deine erste Anwendung starten →](02-deploy.md)**

Vertiefung bei Bedarf: [Cluster, Node und Pod](../levels/01-awareness/units/04-cluster-pods.md).

Quellen (geprüft 08.12.2026): [Kubernetes Basics: Cluster](https://kubernetes.io/docs/tutorials/kubernetes-basics/create-cluster/cluster-intro/), [Minikube Start](https://minikube.sigs.k8s.io/docs/start/), [Docker-Treiber](https://minikube.sigs.k8s.io/docs/drivers/docker/), [Kubernetes Learning Environments](https://kubernetes.io/docs/setup/learning-environment/).
