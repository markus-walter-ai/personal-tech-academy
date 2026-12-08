# Didactic Review – Kubernetes L1/L2

Status: Autor-Selbstreview, kein unabhängiger Review und kein beobachteter Lernertest.

## Durchgeführte Prüfungen
- 15 Units und zwei Level-Indizes gelesen bzw. beim Schreiben überprüft; statische relative Markdown-Dateilinks dieser 17 Seiten gegen den Git-Tree geprüft: keine fehlenden Ziele im geprüften Stand.
- 6 L1-Einheiten (105 min), 9 L2-Einheiten (195 min). Jede Unit hat eine FAQ und einen Mini-Check mit Lösung; Einstieg, geordnete Kursübersicht und Vor/Zurück-Links vorhanden.
- Konzeptfolge: Prozess → mehrere Instanzen → Container → Cluster/Pod → Sollzustand → Plattformwahl → API → Zustandsspeicher → Controller → Scheduler → kubelet → Workload-Typen → Service → Probes → Gesamtfluss.
- Primärquellen zu Kubernetes-Architektur, API-Objekten, Regelkreisen, Pods, Scheduling, Workloads, Service/EndpointSlices und Probes recherchiert. Beispiele abstrahieren asynchrone Abläufe ausdrücklich.
- Order-Service-Beispiel: drei Replikate, App-Port 8000, Service-Port 80; Lastwerte und Adressen illustrativ. Bestehendes Level-3-NGINX-Lab als Ersatzanwendung markiert.
- Bestehende strukturierte Übungs-, Frage- und Topic-IDs nicht verändert. Generische Lernplan-IDs erhalten und zusätzliche Unit-Tasks ergänzt. Keine persönlichen Antworten veröffentlicht.

## Offen vor Skalierung (DID-11/12/15)
- CI und HTML-/Mermaid-Rendering nach PR-Erstellung prüfen. Statische Linkprüfung ersetzt keinen Browser- oder Anchor-Test.
- Details-/Summary-Darstellung, mobile Navigation, Seitenleiste und tatsächliche Lesbarkeit auf Tablet prüfen. Units werden von der bestehenden Engine unter weiteren Inhalten aufgeführt; der geführte Kurs verwendet explizite Navigation. Keine Engine-Erweiterung in diesem PR.
- Lernertest: erste Unit lesen, Prozess/Server/HTTP ohne Vorlage erklären, unklare Stelle mit Unit-ID melden; dann bis Deployment/Service weiterarbeiten und erneut testen.
- Lernzeit und Schwierigkeit sind Schätzungen. Bei beobachteten Lücken Inhalte korrigieren, nicht bloß verlängern.
- Level 3–5, strukturierte Unit-Checks und automatische Generierung der Lernansichten noch nicht auf das neue Format umgestellt. Referenzsystem ist ein konzeptionelles Beispielprojekt; keine neue lauffähige FastAPI-Anwendung oder Infrastruktur.
- Unabhängiger fachlicher und didaktischer Review ausstehend; keine Behauptung, alle Fragen seien beantwortet.

## Entscheidung
Keine neue Bibliothek, kein neues Schema und kein Engine-Umbau: bestehende Markdown-/YAML-Pipeline reicht für das Experiment. Vor Research-Agent-Automatisierung tatsächliches Lernfeedback einholen.
