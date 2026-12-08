# 3. Verstehen, skalieren und einen Ausfall beobachten

**Zeit:** 25–30 min · **Unit-ID:** kubernetes-starter-03

[← Anwendung starten](02-deploy.md) · [Kursstart](../index.md)

Du hast eine HTTP-Antwort aus deinem Kubernetes-Cluster erhalten. Jetzt schauen wir hinter die Kulissen. Wir wollen nicht bloß Befehle lernen, sondern nachvollziehen, wer für welchen Schritt verantwortlich ist.

## Schritt 1 – Untersuche das Ergebnis

```bash
k -n academy-intro get deployment,replicaset,pod
k -n academy-intro describe deployment order-demo
k -n academy-intro logs deployment/order-demo --tail=20
```

Beispiel (gekürzt):

```text
deployment.apps/order-demo             1/1
replicaset.apps/order-demo-7d8f6c4b9f    1
pod/order-demo-7d8f6c4b9f-x2abc         1/1 Running
```

Warum gibt es drei verschiedene Objekte?

- Deployment: beschreibt die gewünschte Anzahl und Anwendungsversion.
- ReplicaSet: hält die gewünschte Anzahl passender Pods. Das Deployment verwaltet es.
- Pod: die konkrete planbare Ausführungseinheit, hier mit einem Container.

```mermaid
flowchart TD
    D[Deployment: 1 Instanz] --> R[ReplicaSet: 1 Pod]
    R --> P[Pod mit Container]
```

Die Pfeile bedeuten Verwaltungsbeziehungen, keinen HTTP-Datenverkehr. Logs sind die Ausgaben eines ausgewählten Containers; describe fasst Objektinformationen und Events zusammen.

## Schritt 2 – Wer hat die Arbeit erledigt?

Als du create deployment ausgeführt hast, hat kubectl den Wunsch an die Kubernetes API gesendet. Der **API Server** verarbeitet Verwaltungsanfragen; **etcd** speichert Kubernetes-Objektzustand. Ein **Controller** beobachtet diesen Zustand und gleicht ihn mit dem gewünschten Zustand ab. Der Deployment Controller verwaltet ein ReplicaSet, dessen Controller passende Pods anlegt. Der **Scheduler** wählt einen geeigneten Node für einen ungebundenen Pod. Der **kubelet**, ein Agent auf diesem Node, veranlasst den Containerstart über eine Container Runtime (die Software, die Container ausführt).

```mermaid
flowchart TD
    K[kubectl] -->|Wunsch| A[API Server]
    A <--> E[(etcd)]
    A <--> C[Controller]
    A <--> S[Scheduler]
    A <--> N[kubelet auf Node]
    N --> R[Runtime]
    R --> P[Container im Pod]
```

Die Pfeile zeigen einen vereinfachten Verwaltungsfluss. Controller, Scheduler und kubelet arbeiten über die API; sie bilden keine synchrone Funktionsaufrufkette. Fachliche HTTP-Anfragen an die Anwendung sind davon unabhängig.

## Schritt 3 – Ändere den gewünschten Zustand

Wir wollen drei statt einer Instanz.

```bash
k -n academy-intro scale deployment order-demo --replicas=3
k -n academy-intro rollout status deployment/order-demo --timeout=120s
k -n academy-intro get pods -o wide
```

Erwartet: drei Pods, normalerweise jeweils Running und 1/1. Du hast keinen Befehl geschrieben, der drei Prozesse direkt startet. Du hast eine Zahl im gewünschten Zustand verändert.

```mermaid
flowchart LR
    D[Soll: 3 Pods] --> C[Controller vergleicht]
    I[Ist: 1 Pod] --> C
    C --> N[2 weitere Pod Objekte]
```

Dieser wiederholte Soll-Ist-Abgleich heißt **Reconciliation**. Wenn keine ausreichenden Ressourcen vorhanden sind, können neue Pods Pending bleiben. Drei Pods auf einem einzigen Minikube-Node sind keine Absicherung gegen den Ausfall dieses Rechners.

## Schritt 4 – Beobachte die Wiederherstellung

Ausschließlich in deinem Lerncluster: Wähle genau einen der gerade angezeigten Pods aus und ersetze POD_NAME im folgenden Befehl durch dessen tatsächlichen Namen. Keine anderen Pods oder Namespaces löschen.

```bash
k -n academy-intro delete pod POD_NAME
k -n academy-intro get pods -w
```

Beobachte, wie ein neuer Pod mit anderem Namen auftaucht. -w bedeutet watch: Änderungen werden fortlaufend angezeigt. Sobald wieder drei Pods bereit sind, beende die Anzeige mit Strg+C. Falls die Ausgabe nicht nach kurzer Zeit den Sollzustand zeigt, untersuche Events und Pod-Status.

```mermaid
flowchart LR
    A[Soll 3 / Ist 3] -->|Ein Pod wird geloescht| B[Soll 3 / Ist 2]
    B -->|Controller fordert Ersatz| C[Neuer Pod]
    C --> D[Soll 3 / Ist 3]
```

Das ist keine garantierte sofortige Wiederherstellung. Es zeigt, wie ein Controller Abweichungen korrigiert, wenn Kapazität und andere Voraussetzungen stimmen. Der neue Pod ist ein neues Objekt, nicht derselbe alte Container. Einzelne abgestürzte Container können dagegen innerhalb desselben Pods vom kubelet neu gestartet werden.

## Mini-Check und Interview

Beantworte ohne Nachlesen:

1. Wer legt den Ersatz-Pod an, wer wählt den Node, wer startet den Container?
2. Warum ist kubectl scale ein Sollzustandswechsel und kein Startskript?
3. Sind drei Instanzen im Single-Node-Cluster hochverfügbar?

<details>
<summary>Musterantwort anzeigen</summary>

Der ReplicaSet Controller gleicht die Pod-Anzahl ab, der Scheduler bindet ungebundene Pods an geeignete Nodes, kubelet und Runtime starten Container. Scale ändert die gewünschte Replikatszahl; mehrere Regelkreise stellen den Zustand her. Auf einem einzigen Node teilen alle Pods dessen Ausfallrisiko. Kapazität, Verteilung und Anwendung müssen gesondert geplant werden.

</details>

## Dein nächster Schritt

Jetzt kennst du die Ausführung. Eine offene Frage bleibt: Wie erreicht ein anderer Dienst die drei wechselnden Pods, ohne deren Namen kennen zu müssen?

[Service und stabiles Netzwerk verstehen](../levels/02-understanding/units/07-service-networking.md) ist die nächste fachliche Vertiefung. Danach kannst du [das bestehende Implementierungs-Lab](../levels/03-implementation/index.md) zu Services, Ressourcen und Rollouts durcharbeiten. Ein eigener durchgängiger Praxis-Schritt 4 ist noch geplant. Die [Wissensbibliothek](../knowledge.md) enthält alle fünf Tiefen und Interviewfragen.

## Aufräumen oder später fortsetzen

Wenn du direkt weiterlernen möchtest, lasse die Ressourcen bestehen. Um nur den Demo-Dienst zu entfernen:

```bash
k -n academy-intro delete deployment order-demo
```

Wenn du Minikube pausieren möchtest, nutze minikube stop -p academy-k8s. Um den gesamten ausschließlich für diesen Kurs angelegten Cluster samt Inhalt bewusst zu entfernen, nutze minikube delete -p academy-k8s. Im Browser-Playground endet die Umgebung mit der Sitzung. Keine anderen Profile löschen.

**Erfolg:** Du kannst die drei Objekte und die wichtigsten Rollen erklären, hast die Skalierung beobachtet und kannst einen Ersatz-Pod anhand seines Namens erkennen.

Quellen (geprüft 08.12.2026): [Kubernetes Basics: Explore](https://kubernetes.io/docs/tutorials/kubernetes-basics/explore/explore-intro/), [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/), [kubectl Referenz](https://kubernetes.io/docs/reference/kubectl/).
