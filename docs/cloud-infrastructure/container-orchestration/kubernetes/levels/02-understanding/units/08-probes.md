# Running ist nicht Ready

**Unit-ID:** kubernetes-l2-08-probes · **Zeit:** 20 min

[← Vom Pod zum stabilen Netzwerkzugriff](07-service-networking.md) · [Kursübersicht](../index.md) · [Der vollständige Weg von Git zur HTTP-Antwort →](09-complete-flow.md)

## Lernziel und Vorwissen

Erkläre die drei Probe-Typen und entscheide, wann Traffic entfernt oder ein Container neugestartet wird.

Vorwissen: [Vom Pod zum stabilen Netzwerkzugriff](07-service-networking.md).

## Ausgangssituation

Ein Order-Pod wurde gestartet, braucht aber 15 Sekunden zur Initialisierung. Wenn der Service schon Requests sendet, erhalten Nutzer Fehler.

## Drei verschiedene Fragen

Eine **Probe** ist eine konfigurierte Gesundheitsprüfung, die der kubelet ausführt. Zum Beispiel fragt er einen HTTP-Pfad ab.

| Probe | Frage | Reaktion bei ausreichend vielen Fehlern |
|---|---|---|
| Readiness | Kann die Anwendung reguläre Anfragen annehmen? | Nicht bereit; normalerweise kein neuer regulärer Service-Traffic |
| Liveness | Muss ein nicht mehr funktionierender Container neu gestartet werden? | Container wird beendet, Restart Policy greift |
| Startup | Ist der Start abgeschlossen? | Verzögert Liveness und Readiness bis zum Erfolg; bei dauerhaftem Fehler Neustart |

```mermaid
flowchart TD
    Start[Prozess startet] --> SP{Startup falls konfiguriert}
    SP -->|Erfolg| R{Readiness}
    SP -->|Fehlerschwelle| Restart[Neustart gemaess Policy]
    R -->|bereit| Traffic[Regulaerer Service Traffic]
    R -->|nicht bereit| Wait[Weiter pruefen]
    Wait --> R
    SP -->|Erfolg| L{Liveness prueft separat}
    L -->|Fehlerschwelle| Restart
```

Die Grafik zeigt logische Entscheidungen, keinen garantierten Zeitablauf. Liveness wartet nicht auf eine erfolgreiche Readiness, sofern keine Startup Probe sie verzögert.

Im Order Service könnten /health/live die Prozessgesundheit und /health/ready die Fähigkeit zur Annahme von Anfragen abbilden. Die bestehenden Endpunkte des fiktiven Systems sind noch kein implementiertes Probe-Design. Eine vorübergehend langsame Datenbank sollte nicht blind einen Neustart aller Order-Container auslösen: Das kann die Störung verstärken.

**Running** ist eine Pod-Phase; **Ready** ist eine Condition (Zustandsbedingung). Ein Pod kann Running sein, obwohl seine Readiness fehlschlägt. Auch eine erfolgreiche Probe beweist nicht, dass alle fachlichen Bestellvorgänge korrekt sind.

## Typische Verständnisfragen

**Ist Readiness ein Neustartbefehl?**

Nein. Der Container kann weiterlaufen; regulärer Traffic wird normalerweise nicht zu ihm geleitet.

**Soll Liveness jede externe Abhängigkeit prüfen?**

Nicht unkritisch. Ein externes Problem, das ein Restart nicht beheben kann, kann sonst Neustartstürme verursachen.

**Sind laufende Requests bei Readiness-Verlust automatisch geschützt?**

Nein. Bestehende Verbindungen und geordnete Beendigung benötigen eigene Behandlung.

## Mini-Übung und Selbstcheck

Eine App startet langsam, antwortet danach korrekt. Welche Probe verhindert zu frühe Liveness-Fehler, welche steuert die Erreichbarkeit?

<details>
<summary>Lösung nach eigenem Versuch anzeigen</summary>

Startup Probe gibt dem Start Zeit; Readiness entscheidet über Bereitschaft für normalen Traffic. Liveness prüft unabhängig, ob ein Neustart erforderlich ist.

</details>

## Merksatz und nächster Schritt

Erkläre die drei Probe-Typen und entscheide, wann Traffic entfernt oder ein Container neugestartet wird. Wenn du die Aufgabe noch nicht erklären kannst, lies die betreffende Erklärung nochmals und versuche es mit eigenen Worten. Als Nächstes: Der vollständige Weg von Git zur HTTP-Antwort.

[← Vom Pod zum stabilen Netzwerkzugriff](07-service-networking.md) · [Kursübersicht](../index.md) · [Der vollständige Weg von Git zur HTTP-Antwort →](09-complete-flow.md)

## Quellen und Versionsstand

Offizielle Kubernetes-Dokumentation, geprüft am 08.12.2026 für die grundlegenden Konzepte; keine bestimmte Cluster-Version vorausgesetzt. Beispielwerte sind fiktiv.

- [Kubernetes: concepts/workloads/pods/probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Kubernetes: concepts/services-networking/service](https://kubernetes.io/docs/concepts/services-networking/service/)
