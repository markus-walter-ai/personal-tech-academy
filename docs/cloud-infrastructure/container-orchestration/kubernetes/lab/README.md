# Kubernetes Lab

Das Lab verwendet kind und einen temporären Kubernetes-Cluster. Es ist optional lokal ausführbar oder auf einem isolierten GitHub-hosted Runner. Es benötigt Docker, kind und kompatibles kubectl. Siehe [kind Quick Start](https://kind.sigs.k8s.io/docs/user/quick-start).

Dateien: [manifest.yml](manifest.yml), [run.sh](run.sh). Aus dem Lab-Verzeichnis: `bash run.sh`. Das Skript erstellt einen eigenen Cluster und eine separate kubeconfig und entfernt beides nach dem Lauf. Keine Produktionskontexte verwenden. Der manuelle Workflow **Kubernetes reference lab** kann nach dem Merge unter GitHub Actions gestartet werden. Er erstellt und entfernt den Cluster auf einem GitHub-hosted Runner. Die bestehende Docs-CI startet keine Cluster. GitHub Actions-Nutzungslimits gelten.

Erwartung: zwei bereite Pods, HTTP 200 über den Service aus einem Client-Pod, danach drei Replikate und Ersatz eines gelöschten Pods. Das Image verwendet einen konkreten Beispieltag, keinen kryptografischen Digest; vor produktiver Nutzung aktuelle geprüfte Images/Digests wählen. Das Lab ist noch nicht tatsächlich ausgeführt worden. 
