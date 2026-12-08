# Vom Pod zum stabilen Netzwerkzugriff

**Unit-ID:** kubernetes-l2-07-service-networking · **Zeit:** 25 min

[← Deployment, StatefulSet, Job und DaemonSet](06-workload-types.md) · [Kursübersicht](../index.md) · [Running ist nicht Ready →](08-probes.md)

## Lernziel und Vorwissen

Verfolge einen HTTP-Aufruf über DNS, Service und EndpointSlices und erkläre Labels, Selector und Ports.

Vorwissen: [Deployment, StatefulSet, Job und DaemonSet](06-workload-types.md).

## Ausgangssituation

Die drei Order-Pods besitzen Adressen, aber ein Ersatz-Pod kann eine neue IP bekommen. Wie erreicht ein Client weiterhin order-service?

## Namen statt wechselnde Adressen

Eine IP-Adresse identifiziert ein Netzwerkziel. DNS (Domain Name System) löst Namen in Adressen auf. Der Service ist ein API-Objekt, das bei einem üblichen ClusterIP-Service einen stabilen internen Zugriffspunkt bietet. **ClusterIP** ist eine virtuelle IP innerhalb des Clusters, kein zusätzlicher Container.

Pods tragen **Labels**, Schlüssel-Wert-Markierungen wie app: order. Ein **Selector** beschreibt, welche Labels passen müssen. Der Service-Controller erzeugt für einen Service mit Selector **EndpointSlices**: API-Objekte mit Backend-Adressen, Ports und Zustandsinformationen. Die Netzwerkimplementierung nutzt diese Informationen für die Datenweiterleitung.

Beispiel mit fiktiven Adressen:
- Service order-service im Namespace shop: 10.96.5.20, Port 80.
- Pod A: 10.244.1.8:8000, Pod B: 10.244.2.9:8000.
- Beide haben app: order und sind bereit.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: order-service
  namespace: shop
spec:
  selector:
    app: order
  ports:
    - port: 80
      targetPort: 8000
```

port ist die Service-Schnittstelle, targetPort der Zielport der Anwendung. Der Selector muss zu den Pod-Labels passen.

```mermaid
flowchart TD
    C[Client Pod] -->|DNS Anfrage| DNS[Cluster DNS]
    DNS -->|Service IP| C
    C -->|HTTP an Port 80| S[Service Datenebene]
    S -->|Port 8000| A[Pod A]
    S -->|Port 8000| B[Pod B]
    E[EndpointSlices] -. Backends .-> S
```

DNS hilft beim Finden; die HTTP-Verbindung verwendet die Service-Datenebene. EndpointSlices sind Metadaten und leiten selbst keine Pakete weiter. Ein Client im selben Namespace kann typischerweise http://order-service verwenden. Über Namespace-Grenzen z. B. order-service.shop; vollständige DNS-Namen hängen von der Cluster-Domain ab.

Die Netzwerkimplementierung wird oft über CNI (Container Network Interface) angebunden. Ein Service ist normalerweise kein vollständiges HTTP-API-Gateway. Externer Zugriff benötigt gegebenenfalls LoadBalancer, Ingress oder Gateway plus passende Implementierung; das ist spätere Vertiefung.

## Typische Verständnisfragen

**Warum braucht der Service keinen festen Pod-Namen?**

Er wählt passende Pods über Labels und nutzt aktualisierte Endpunktinformationen.

**Ist DNS ein Load Balancer?**

Nicht dasselbe. Beim üblichen ClusterIP-Service liefert DNS die Service-Adresse; die Datenebene verteilt Verbindungen.

**Was wenn der Selector falsch ist?**

Dann fehlen passende Endpunkte; ein vorhandener Service-Name beweist keine nutzbaren Backends.

## Mini-Übung und Selbstcheck

Ein Pod trägt app: orders, der Service selektiert app: order. DNS funktioniert. Warum scheitert der HTTP-Aufruf möglicherweise?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Selector und Label stimmen nicht überein. Daher gibt es für diesen Pod keinen passenden Service-Endpunkt. Prüfe EndpointSlices, Labels und Readiness; DNS allein reicht nicht.

</details>

## Merksatz und nächster Schritt

Verfolge einen HTTP-Aufruf über DNS, Service und EndpointSlices und erkläre Labels, Selector und Ports. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Running ist nicht Ready.

[← Deployment, StatefulSet, Job und DaemonSet](06-workload-types.md) · [Kursübersicht](../index.md) · [Running ist nicht Ready →](08-probes.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/services-networking/service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Kubernetes: concepts/services-networking/endpoint-slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
