# Cluster, Node und Pod

**Unit-ID:** kubernetes-l1-04-cluster-pods · **Zeit:** 20 min

[← Warum wir Anwendungen paketieren](03-containers.md) · [Kursübersicht](../index.md) · [Sollzustand statt manueller Befehlsfolge →](05-desired-state.md)

## Lernziel und Vorwissen

Ordne Cluster, Node, Pod und Container anhand einer konkreten Verteilung ein.

Vorwissen: [Warum wir Anwendungen paketieren](03-containers.md).

## Ausgangssituation

Wir können den Order Service als Container starten. Wie kann ein System die Ausführung auf mehreren Rechnern beschreiben?

## Eine gemeinsame Verwaltungsgrenze

Ein **Cluster** ist hier eine Kubernetes-Umgebung aus Rechnern und einer Steuerung. Ein **Node** ist ein registrierter Rechner (häufig eine virtuelle Maschine), der Ressourcen zur Ausführung bereitstellt. **Control Plane** bezeichnet die Steuerung des Clusters; **Worker Nodes** führen vor allem Anwendungen aus. Die Rollen können in kleinen Testclustern auf demselben Rechner liegen.

Kubernetes platziert normalerweise nicht einzelne Container unabhängig voneinander, sondern **Pods**. Ein Pod ist die kleinste planbare Ausführungseinheit und enthält einen oder mehrere eng zusammengehörige Container. Container desselben Pods teilen einen Netzwerk-Namensraum (eine gemeinsame Sicht auf Netzwerkadressen und Ports); sie können über localhost kommunizieren und gemeinsame Volumes nutzen. Ein Volume ist bereitgestellter Speicher.

```mermaid
flowchart TD
    CP[Control Plane] -. verwaltet .-> N1
    CP -. verwaltet .-> N2
    subgraph N1[Worker Node 1]
      P1[Pod A mit Order Container]
      P2[Pod B mit Order Container]
    end
    subgraph N2[Worker Node 2]
      P3[Pod C mit Order Container]
    end
```

Kästen zeigen Zugehörigkeit; gestrichelte Pfeile stehen für Verwaltung. Drei Pods entsprechen hier drei Order-Service-Instanzen. Ein Pod wird einem Node zugeordnet. Wird ein Pod ersetzt, entsteht ein neues Objekt, nicht einfach derselbe Pod auf einem anderen Rechner.

Warum mehrere Container in einem Pod? Manchmal benötigt ein Dienst einen eng gekoppelten Hilfsprozess, der mit ihm Netzwerk oder Dateien teilt. Für unabhängig skalierbare Anwendungen verwenden wir getrennte Pods.

**Merke:** Ein Pod ist keine VM, kein Container-Image und kein Load Balancer.

## Typische Verständnisfragen

**Muss jeder Pod genau einen Container enthalten?**

Nein. Ein Container ist häufig; mehrere eng zusammengehörige Container sind möglich.

**Hat jeder Container im Pod seine eigene IP?**

Normalerweise teilen die Container im Pod dieselbe Pod-IP und denselben Portbereich.

**Kann ein Pod über zwei Nodes verteilt werden?**

Nein. Seine Container laufen auf demselben zugewiesenen Node.

## Mini-Übung und Selbstcheck

Zeichne zwei Nodes mit drei Pods. Ein Pod soll einen zusätzlichen Hilfscontainer enthalten. Wie viele Pods und Container sind es?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Drei Pods und vier Container. Der zusätzliche Container gehört zum selben Pod wie eine Order-Instanz; die beiden werden zusammen platziert.

</details>

## Merksatz und nächster Schritt

Ordne Cluster, Node, Pod und Container anhand einer konkreten Verteilung ein. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Sollzustand statt manueller Befehlsfolge.

[← Warum wir Anwendungen paketieren](03-containers.md) · [Kursübersicht](../index.md) · [Sollzustand statt manueller Befehlsfolge →](05-desired-state.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/architecture](https://kubernetes.io/docs/concepts/architecture/)
- [Kubernetes: concepts/workloads/pods](https://kubernetes.io/docs/concepts/workloads/pods/)
