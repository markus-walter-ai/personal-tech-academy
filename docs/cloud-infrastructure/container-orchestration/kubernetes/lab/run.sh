#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v kind >/dev/null
command -v kubectl >/dev/null
name=academy-k8s
if kind get clusters | grep -Fxq "$name"; then
  echo "Cluster already exists; refusing to modify it" >&2
  exit 1
fi
temp="$(mktemp -d)"
created=false
cleanup() {
  if [ "$created" = true ]; then kind delete cluster --name "$name" || true; fi
  rm -rf "$temp"
}
trap cleanup EXIT
created=true
kind create cluster --name "$name" --kubeconfig "$temp/kubeconfig" --wait 120s
k() { kubectl --kubeconfig "$temp/kubeconfig" --context "kind-$name" -n academy-lab "$@"; }
k apply -f manifest.yml
k rollout status deployment/academy-web --timeout=120s
k get pods,svc,endpointslices
k run http-check --image=nginx:1.28.0-alpine --restart=Never --command -- sh -ec 'wget -qO- http://academy-web/ | grep -q nginx'
# Wait for the process to finish successfully, not merely for Pod readiness.
k wait --for=jsonpath='{.status.phase}'=Succeeded pod/http-check --timeout=120s
k scale deployment/academy-web --replicas=3
k rollout status deployment/academy-web --timeout=120s
old="$(k get pods -l app=academy-web -o jsonpath='{.items[0].metadata.name}')"
k delete pod "$old" --wait=true --timeout=120s
k wait --for=jsonpath='{.status.readyReplicas}'=3 deployment/academy-web --timeout=120s
k rollout status deployment/academy-web --timeout=120s
test "$(k get deploy academy-web -o jsonpath='{.status.readyReplicas}')" = 3
if k get pod "$old" >/dev/null 2>&1; then exit 1; fi
k get pods -l app=academy-web
echo "Lab checks passed"
