# Lösung: Rollout und Rollback planen

Im isolierten Lab mit explizitem Kontext: kubectl --context kind-academy-k8s -n academy-lab set image deploy/academy-web web=nginx:does-not-exist; rollout status mit Timeout; describe pod; rollout undo deploy/academy-web; rollout status erneut. Das automatische Lab räumt seinen Cluster bereits am Ende auf; für diese Zusatzübung einen eigenen Wegwerfcluster erstellen.
