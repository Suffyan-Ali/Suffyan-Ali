# Kubernetes fieldwork

**25 independent projects by [Suffyan Ali](https://github.com/Suffyan-Ali)**  
[Cluster test runs](https://github.com/Suffyan-Ali/Suffyan-Ali/actions/workflows/kubernetes-labs.yml) · [Test workflow](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/.github/workflows/kubernetes-labs.yml) · [LinkedIn](https://www.linkedin.com/in/suffyanali)

Start with a question you would ask during an incident. Every project includes its own manifests, a walkthrough, a diagram, a test that catches a deliberate mistake and a live experiment for an isolated kind cluster.

## Three starting points

| Question | Project | Evidence to look for |
| --- | --- | --- |
| Can the previous version keep serving during a broken rollout? | [Recover a stalled Deployment](https://github.com/Suffyan-Ali/k8s-rollout-rescue) | Two available replicas and a recovered Pod template |
| Is the backup usable? | [Restore a verified backup into a second volume](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-restore-drill) | A rejected corrupt archive, matching restored bytes and a ledger total of 20 |
| Why is a four-GPU request still waiting? | [Why four free GPUs can leave a Pod Pending](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-gpu-binpack) | Per-node memory and device constraints in a CPU-only simulator |

## How to use the series

1. Open any project and follow section 1 to run the tests without Kubernetes.
2. Create the two-worker kind cluster once. Reuse it for the other projects. Run each lab in its own directory.
3. Read the observed outcome, the resource status and Events. Change one assumption and predict the next result before running again.
4. Clean up each namespace when finished. Reserve cluster deletion for the end.

## 1. Deliver and recover

| Lab | Project | Experiment |
| --- | --- | --- |
| 01 | [Recover a stalled Deployment](https://github.com/Suffyan-Ali/k8s-rollout-rescue) | Break a readiness check during a rolling update, preserve two serving replicas and undo the bad revision. |
| 02 | [Switch traffic between two releases](https://github.com/Suffyan-Ali/k8s-blue-green-switch) | Route new HTTP requests from blue to green with a Service selector, verify the response and switch back. |
| 03 | [Drain a live Pod without restarting it](https://github.com/Suffyan-Ali/k8s-readiness-drain) | Remove a Pod from ready Service endpoints, then restore traffic while preserving its UID and restart count. |
| 04 | [Trace a configuration change into a running Pod](https://github.com/Suffyan-Ali/k8s-config-projection) | Compare a ConfigMap volume with an environment variable after changing the same key at runtime. |
| 05 | [Gate startup on a verified artifact](https://github.com/Suffyan-Ali/k8s-artifact-gate) | Check an application bundle in an init container before the web server is allowed to start. |

## 2. Networking and access

| Lab | Project | Experiment |
| --- | --- | --- |
| 06 | [Prove stable network identity after replacement](https://github.com/Suffyan-Ali/k8s-stateful-dns) | Replace a StatefulSet member and resolve the same ordinal through headless Service DNS. |
| 07 | [Measure NetworkPolicy enforcement](https://github.com/Suffyan-Ali/k8s-network-policy) | Compare two clients against the same Pod IP before and after applying an ingress rule. Report whether the data plane enforces it. |
| 08 | [Test an operator’s permission boundary](https://github.com/Suffyan-Ali/k8s-rbac-boundaries) | Create a namespace-scoped support identity and prove it can read Pods and logs while writes and Secret reads are denied. |
| 09 | [Enforce a namespace resource budget](https://github.com/Suffyan-Ali/k8s-quota-guard) | Inspect admission defaults and reproduce a rejected CPU request without starting an expensive Pod. |
| 10 | [Check restricted Pod admission](https://github.com/Suffyan-Ali/k8s-restricted-admission) | Run a non-root workload and dry-run a deliberately incomplete security context against namespace admission. |

## 3. Scheduling and reliability

| Lab | Project | Experiment |
| --- | --- | --- |
| 11 | [Measure voluntary disruption headroom](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-disruption-budget) | Compare the same two healthy replicas under two PodDisruptionBudget settings without draining a node. |
| 12 | [Balance replicas across failure domains](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-topology-spread) | Schedule four replicas on two workers and compute actual hostname skew from Pod placement. |
| 13 | [Recover an unschedulable workload](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-pending-diagnostics) | Trace a Pending Pod to a missing node label and remove the constraint from the owning Deployment. |
| 14 | [Calculate HPA recommendations from CPU demand](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-hpa-planner) | Test four CPU scenarios against a bounded scaling model and inspect the live autoscaler target. |
| 15 | [Diagnose a container restart from previous logs](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-restart-forensics) | Trigger one controlled exit, recover on the next start and correlate the previous log with the termination record. |

## 4. Data and batch processing

| Lab | Project | Experiment |
| --- | --- | --- |
| 16 | [Prove data survives Pod replacement](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-volume-survival) | Write a unique receipt to a persistent volume, replace its writer and compare the receipt and claim identity. |
| 17 | [Restore a verified backup into a second volume](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-restore-drill) | Archive synthetic ledger records, catch an intentionally damaged copy and verify a restore on a separate PVC. |
| 18 | [Shard a dataset with an Indexed Job](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-indexed-batch) | Split twelve records over four completion indexes, cap concurrency at two and verify coverage independently of Pod order. |
| 19 | [Replay a scheduled task on demand](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-cron-replay) | Create a one-off Job from a suspended UTC CronJob and verify its output without waiting for the clock. |
| 20 | [Correlate application events through a sidecar](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-log-sidecar) | Write a structured event to a shared volume and prove a separate collector emits the same request ID to stdout. |

## 5. AI infrastructure and observability

| Lab | Project | Experiment |
| --- | --- | --- |
| 21 | [Detect fast error-budget consumption](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-slo-burn-rate) | Run a two-window SLO evaluator as a Kubernetes Job and separate sustained failures from a short spike. |
| 22 | [Why four free GPUs can leave a Pod Pending](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-gpu-binpack) | Run a whole-GPU placement simulator as a CPU-only Job and compare node fragmentation, memory and placement order. |
| 23 | [Stop a release when a canary regresses](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-canary-analysis) | Use request counts, errors and p95 latency to return a reproducible promote, hold or rollback decision. |
| 24 | [Keep a cold inference replica out of service](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-model-warmup) | Simulate model loading with an explicit gate and verify startup, readiness and EndpointSlice membership before serving traffic. |
| 25 | [Size an inference queue under burst traffic](https://github.com/Suffyan-Ali/Suffyan-Ali/tree/main/kubernetes/k8s-inference-queue) | Replay synthetic requests in a CPU-only Kubernetes Job and compare queue delay, saturation and admission limits. |

## What the checks establish

The workflow creates a separate temporary kind cluster per track and reports the tested Git revision for each project. Open the run log to compare the revision with the latest commit. A change to a separate project requires a fresh run from the Actions tab.

The network policy lab reports whether the cluster enforces the rule. Check its output before claiming isolation. The HPA calculator uses sample measurements. GPU capacity, SLO decisions, canary analysis and inference queues use synthetic inputs. The model warmup lab runs an HTTP fixture. These are reproducible teaching environments. No production data or GPU hardware is needed.
