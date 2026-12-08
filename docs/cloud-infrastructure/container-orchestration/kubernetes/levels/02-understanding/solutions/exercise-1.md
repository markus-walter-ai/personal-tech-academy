# Solution: Draw the reconciliation flow

The API server stores the Deployment in etcd. The Deployment controller manages a ReplicaSet. The ReplicaSet controller creates two Pod objects. The scheduler assigns each Pod to a Node. The kubelet and runtime start the containers. The kubelet reports status. The HTTP client resolves the Service name and connects through the Service network to an available Pod. These steps form independent control loops, not one synchronous function call.
