# Level 3 – Deploy, test and update an application

You know how Kubernetes starts a Pod. Now you will describe an application in YAML, deploy it and test it. You will also change its replica count and recover from a failed update.

You can read all examples without a cluster. To execute them, use a dedicated learning cluster. Never use a production context. The example uses NGINX as a small HTTP application. It stands in for the future Python Order Service. The existing automated lab uses the same HTTP pattern but a different name.

## 1. Prepare a safe environment

!!! note "Definition: Context"

    A kubectl context selects a cluster, a user and usually a namespace.

!!! note "Definition: Namespace"

    A namespace separates the names of many API objects. It does not provide complete isolation.


Use the [cluster setup lesson](../../course/01-cluster.md) if you do not have a cluster. That lesson defines a shell function named k. The function uses only your learning context. Use the same terminal for the commands in this chapter.

```bash
k get nodes
k get namespace academy-intro
```

Expected result: a Node with status Ready and a namespace named academy-intro with status Active. Stop if the context or namespace is not your own learning environment.

If you used the starter course, its Deployment is named order-demo. This chapter uses academy-web instead. Keep them separate. Do not use any existing resource that belongs to another person.

## 2. Write a Deployment

!!! note "Definition: Declarative configuration"

    Declarative configuration describes the required result instead of a sequence of actions.

    **Example:** Set replicas to 2. Kubernetes decides how to start two Pods.


Create a file named web.yml with this content. The first object describes the application. The second object describes its network entry point.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: academy-web
  namespace: academy-intro
spec:
  replicas: 2
  selector:
    matchLabels:
      app: academy-web
  template:
    metadata:
      labels:
        app: academy-web
    spec:
      automountServiceAccountToken: false
      containers:
        - name: web
          image: nginx:1.28.0-alpine
          ports:
            - name: http
              containerPort: 80
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              cpu: 200m
              memory: 128Mi
          readinessProbe:
            httpGet:
              path: /
              port: http
            periodSeconds: 3
          livenessProbe:
            httpGet:
              path: /
              port: http
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: academy-web
  namespace: academy-intro
spec:
  selector:
    app: academy-web
  ports:
    - port: 80
      targetPort: http
  type: ClusterIP
```

This is a learning manifest, not a production security baseline. The image tag is an illustrative version. A tag can change; production should use approved images and verified digests.

### Read the manifest

The Deployment requires two Pods. Its selector matches the label app: academy-web. The template gives each new Pod that label. Both objects use the same namespace. The Service independently selects matching Pods.

The container is named web. The named port http refers to port 80. The Service uses targetPort: http to find that port. The field containerPort does not expose a port outside the cluster.

!!! note "Definition: Resource request"

    A resource request tells Kubernetes how much CPU or memory a container needs for scheduling and resource allocation.

!!! note "Definition: Resource limit"

    A resource limit sets a boundary for container resource use. CPU limits can cause throttling. Memory limits can cause the kernel to kill a process.


The example requests 50m CPU and 32Mi memory per container. It limits CPU to 200m and memory to 128Mi. These are illustrative values. Use measurements to select production values.

!!! note "Definition: Readiness probe"

    A readiness probe checks whether a container can receive normal traffic.

!!! note "Definition: Liveness probe"

    A liveness probe checks whether a container needs a restart.

!!! note "Definition: Startup probe"

    A startup probe gives a slow application time to start before readiness and liveness checks begin.


The two configured probes request the root path of the web server. The startup probe is not necessary for this small example. For a slow application, set startup timing based on measurements.

The option automountServiceAccountToken: false prevents the default automatic token mount for these Pods. The web server does not need to call the Kubernetes API.

## 3. Submit the configuration

First ask the API to validate the manifest without storing it.

```bash
k apply --dry-run=server -f web.yml
```

A server-side dry run checks the operation against the API server. It is not a test of the running application.

```bash
k apply -f web.yml
k -n academy-intro rollout status deployment/academy-web --timeout=120s
k -n academy-intro get deployment,pods,svc
```

Sample output, with shortened Pod names:

```text
deployment.apps/academy-web    2/2
pod/academy-web-abc-001        1/1 Running
pod/academy-web-abc-002        1/1 Running
service/academy-web           ClusterIP   10.96.5.20   80/TCP
```

Names and addresses vary. The two Pods should become ready. If they do not, use describe to check the events before you change anything.

```mermaid
flowchart TD
    File[web.yml] -->|apply| API[API server]
    API -.-> D[Deployment]
    D -.-> P1[Pod 1]
    D -.-> P2[Pod 2]
    Client --> S[Service]
    S --> P1
    S --> P2
```

Dotted arrows represent management. Solid arrows from the client represent network access.

## 4. Test the actual Service

!!! note "Definition: EndpointSlice"

    An EndpointSlice records backend addresses, ports and conditions for a Service.


First inspect the endpoint information.

```bash
k -n academy-intro get endpointslices -l kubernetes.io/service-name=academy-web
k -n academy-intro get pods -l app=academy-web -o wide
```

Compare the endpoint addresses to the Pod addresses. For the actual HTTP test, create a temporary client Pod. It uses the learning image to obtain wget.

```bash
k -n academy-intro run http-check --image=nginx:1.28.0-alpine --restart=Never --command -- sh -ec 'wget -qO- http://academy-web/ | grep -q nginx'
k -n academy-intro wait --for=jsonpath='{.status.phase}'=Succeeded pod/http-check --timeout=120s
k -n academy-intro get pod http-check
k -n academy-intro delete pod http-check
```

The request travels through the Service from inside the cluster. The check succeeds only if wget returns the expected page content. The client Pod should finish with phase Succeeded. If the wait fails, inspect the client Pod and its logs before deleting it. If http-check already exists, use a different name or remove only your own completed check.

To view the web page from your own machine, use a temporary local port forward in one terminal:

```bash
k -n academy-intro port-forward --address 127.0.0.1 service/academy-web 8080:80
```

In a second terminal on the same host, run `curl -i http://127.0.0.1:8080/`. Expect HTTP 200 and the NGINX page. Stop the forward with Ctrl+C. Port forwarding selects a Pod through the API path. It does not test the normal Service network path, which is why we use the client Pod first.

## 5. Change the number of Pods

!!! note "Definition: Horizontal scaling"

    Horizontal scaling changes the number of application instances.


```bash
k -n academy-intro scale deployment academy-web --replicas=3
k -n academy-intro rollout status deployment/academy-web --timeout=120s
k -n academy-intro get pods -l app=academy-web
```

You changed the desired state from two to three. The controller creates a new Pod. The Service can find the new endpoint after it becomes ready.

If Git still contains replicas: 2, the next apply can change the count back. For normal delivery, update the source manifest too. Do not confuse an experiment with a durable configuration change.

Try a recovery experiment in your lab. Select one of the Pods from the output. Replace POD_NAME with its actual name.

```bash
k -n academy-intro delete pod POD_NAME
k -n academy-intro get pods -w
```

Observe the replacement Pod. Stop the watch with Ctrl+C when three Pods are ready. Check the new name and the Deployment status. Three Pods on one Node do not protect against a Node failure.

## 6. Understand updates and rollback

!!! note "Definition: Rolling update"

    A rolling update replaces Pods in stages so that old and new versions can exist at the same time.

!!! note "Definition: maxSurge"

    maxSurge limits how many extra Pods a Deployment can create during an update.

!!! note "Definition: maxUnavailable"

    maxUnavailable limits how many desired replicas may be unavailable during an update.


For three desired replicas, maxSurge: 1 allows up to one additional non-terminating replica during a normal update. maxUnavailable: 0 requires the controller to preserve the desired available count as it manages the update. These settings are not a guarantee of application availability.

In your learning cluster, set these values:

```bash
k -n academy-intro patch deployment academy-web --type=merge -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
k -n academy-intro rollout history deployment/academy-web
```

Now simulate a failed release with an intentionally invalid image tag.

```bash
k -n academy-intro set image deployment/academy-web web=nginx:does-not-exist
k -n academy-intro rollout status deployment/academy-web --timeout=60s
k -n academy-intro get pods -l app=academy-web
k -n academy-intro describe pods -l app=academy-web
```

The wait should time out if the new tag cannot be downloaded. Events should identify the image failure. Existing healthy replicas can continue to serve traffic. Exact behavior depends on resources and the current rollout.

!!! note "Definition: Rollback"

    A rollback restores an earlier Deployment revision. It does not undo external changes such as a database migration.


```bash
k -n academy-intro rollout undo deployment/academy-web
k -n academy-intro rollout status deployment/academy-web --timeout=120s
k -n academy-intro get pods -l app=academy-web
```

Verify the image, available replicas and HTTP response again. An undo command alone is not evidence that the application has recovered.

## 7. Add configuration safely

!!! note "Definition: ConfigMap"

    A ConfigMap stores non-secret configuration that a Pod can use.

!!! note "Definition: Secret"

    A Secret stores sensitive data such as a credential. Access controls and storage protection are still necessary.


Base64 is a reversible encoding. It is not encryption. Do not put real passwords, tokens or Secret values in this public learning repository. Use an approved secret-management process in production.

## 8. Recognize common failures

| Observation | First action |
|---|---|
| Pending | Check Pod events and resource requests. |
| ImagePullBackOff | Check the image name, registry and access. |
| CrashLoopBackOff | Check the previous container logs and exit reason. |
| Running, not Ready | Check readiness and application dependencies. |
| No matching endpoints | Compare the Service selector and Pod labels. |

Use `k -n academy-intro describe pod POD_NAME` for events and state. Use `k -n academy-intro logs POD_NAME --previous` for logs from a previous container instance, if one exists.

## 9. Complete the lab

The [automated kind lab](../../lab/README.md) provides another route. It creates its own cluster and namespace, performs an HTTP check, scales and checks recovery. The GitHub Actions workflow is optional. Its result proves that a script ran, not that you understand the steps.

To remove only this chapter's resources:

```bash
k delete -f web.yml
```

If you changed the filename, use the actual filename. Do not delete the starter course or unrelated namespaces. Stop or delete the learning cluster when you no longer need it.

??? question "Why can a Service have no usable endpoints even when the Deployment exists?"

    The Pods may not be ready. The Service selector may not match their labels. The Deployment object alone does not prove that the application can receive traffic.

??? question "What is the difference between a request and a limit?"

    The scheduler uses requests to decide where a Pod fits. Limits restrict resource use. CPU use can be throttled; excessive memory use can lead to process termination.

You complete Level 3 when you can deploy from a manifest, explain its fields, verify an HTTP request, scale and demonstrate recovery. Keep your evidence private. Reading the sample commands is not a practical test.

[Exercises](practice.md) · [Interview questions](interview.md) · [Quiz](quiz.md) · [Level 4](../04-production/index.md)

## Sources

Primary references, accessed 2026-12-08. Examples are original teaching models. They use stable Kubernetes APIs. Check your cluster version before execution.

- [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Resources](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
