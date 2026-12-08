# Review – Hands-on-first Einstieg

## Recherche und Designentscheidung (08.12.2026)
| Quelle | Übernommenes didaktisches Prinzip |
|---|---|
| [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/) | Cluster, Deployment, Untersuchung, Erreichbarkeit, Skalierung und Updates als zusammenhängende Lernreise |
| [Hello Minikube](https://kubernetes.io/docs/tutorials/hello-minikube/) | Beispielanwendung mit beobachtbarem Ergebnis, Status und Logs |
| [Viewing Pods and Nodes](https://kubernetes.io/docs/tutorials/kubernetes-basics/explore/explore-intro/) | Beobachtungen aus get/describe/logs als Einstieg in technische Erklärung |
| [Minikube Start](https://minikube.sigs.k8s.io/docs/start/) und [Docker Driver](https://minikube.sigs.k8s.io/docs/drivers/docker/) | Installation und Cluster-Start getrennt; mit Treiber und passendem kubectl |
| [Learning Environment](https://kubernetes.io/docs/setup/learning-environment/) und [Killercoda Playground](https://killercoda.com/playgrounds/scenario/kubernetes) | Option ohne lokale Einrichtung |
| [Docker Linux Postinstall](https://docs.docker.com/engine/install/linux-postinstall/) | Berechtigungen transparent behandeln |

Eigene deutschsprachige Lektionen; keine kopierten Tutorialtexte. Die offizielle Reihenfolge wird für den Pilot verdichtet, mit privater Portweiterleitung als erstem HTTP-Nachweis. NGINX ist ein Ersatz für die spätere Order-API.

## Umfang und Grenzen
Drei neue Kurslektionen plus vereinfachte Topic- und Academy-Startseite. Bisherige Architekturübersicht nach knowledge.md verschoben, alle fünf Levels und Assessment-IDs unverändert. Lernpfad ist eine zusätzliche Sicht, keine neue Knowledge-Engine. Seitennavigation wird weiterhin vom bestehenden Build ergänzt. Automatische Task-Board-Integration, weitere Praxislektionen und ein tatsächliches Python-Deployment sind nicht Teil dieses Pilots.

Autor-Selbstreview: Lernziele, Beispielzustände, Abfolge, Kontext und Namespace, mögliche Fehler und Cleanup geprüft. Live-Seite ließ sich über den Abruf nicht öffnen; Repository-Quelltext geprüft. Ausgaben sind illustrative Beispiele, nicht Testlogs. Befehle und tatsächliche Cluster-Ausführung, Browser-/Mermaid-Rendering, unabhängiger Review und Lernertest ausstehend. Die veröffentlichte Website bleibt bis zum Merge unverändert.

Statische Prüfung: 34 relative Markdown-Dateilinks in den geänderten Kurs-/Übersichtsseiten und Review/Design-Dokumenten gegen den Git-Tree aufgelöst; keine fehlenden Ziele. Keine Prüfung von HTML-Ankern oder Live-Rendering.
