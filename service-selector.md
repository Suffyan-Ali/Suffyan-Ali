[Profile](./README.md) / Kubernetes networking

# The Pods are Ready. Why is the Service unreachable?

A Pod can pass its readiness probe and still receive no traffic through a particular Service. The Service may be selecting a different set of Pods.

This exercise uses the names from my [NGINX GitOps project](https://github.com/Suffyan-Ali/kubernetes-gitops-automation). The mismatch below is simulated. The checked-in [Service](https://github.com/Suffyan-Ali/kubernetes-gitops-automation/blob/main/service.yaml) and [Deployment](https://github.com/Suffyan-Ali/kubernetes-gitops-automation/blob/main/deployment.yaml) both use `app: nginx`.

## 1. Check the label that matters

Imagine that a change introduces an extra suffix in the Service selector.

| Field | Example value |
| --- | --- |
| Deployment `spec.template.metadata.labels.app` | `nginx` |
| Service `spec.selector.app` | `nginx-web` |
| Ready Pods with `app=nginx` | 2 |
| Pods selected by the Service | 0 |

The Deployment's own labels can be different. Compare the Service selector with the labels on the Pods themselves, in the same namespace.

## 2. Inspect the running objects

With the root Kustomize configuration deployed in a lab, use these read-only checks.

```bash
kubectl -n demo-app get pods --show-labels
kubectl -n demo-app get service nginx-service -o yaml
kubectl -n demo-app get endpointslices \
  -l kubernetes.io/service-name=nginx-service -o yaml
```

Check every selector key. In the simulated failure, `kubectl -n demo-app get pods -l app=nginx-web` finds nothing. If the EndpointSlices contain addresses with `ready: false`, inspect readiness and termination instead of assuming a label mismatch.

## 3. Fix the source and verify the route

Correct the selector in Git so the controller can reconcile it. The relevant change in `service.yaml` is one line.

```diff
 spec:
   selector:
-    app: nginx-web
+    app: nginx
```

Run `kubectl kustomize .` from the GitOps repository root to review the rendered resources, including labels added by Kustomize. After sync, compare the ready endpoint addresses with the Pod IPs.

```bash
kubectl -n demo-app get pods -l app=nginx -o wide
kubectl -n demo-app get endpointslices \
  -l kubernetes.io/service-name=nginx-service -o yaml
```

From an existing client Pod in the same namespace with curl installed, run `curl -fsS http://nginx-service:80/`. Expect the NGINX page. If the endpoints are ready but the request still fails, check DNS, the target port, the application listener and NetworkPolicies.

[Debugging Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [EndpointSlice conditions](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
