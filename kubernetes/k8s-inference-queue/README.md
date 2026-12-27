# Size an inference queue under burst traffic

**Kubernetes fieldwork · 25 / 25 · AI infrastructure and observability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/workloads/controllers/job/)

Replay synthetic requests in a CPU-only Kubernetes Job and compare queue delay, saturation and admission limits.

## The engineering problem

Two requests can run concurrently. One additional request can wait. When four requests arrive at time zero, the fourth exceeds this limit and is rejected. The model tracks finish times using a priority queue. Requests finishing at an arrival timestamp free their slots first. All durations use milliseconds. The runner builds an inputs ConfigMap from the two linked files before applying the Job. Run `python3 analysis.py` to see the same calculation locally.

~~~mermaid
flowchart TD
  A[Request arrives] --> B{Running plus waiting full?}
  B -->|Yes| C[Reject]
  B -->|No| D[Find earliest worker]
  D --> E[Measure wait and completion]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Job/queue`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The replay Job has a CPU ceiling and a bounded execution deadline.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.
- [analysis.py](analysis.py) · [cases.json](cases.json)

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-inference-queue
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install PyYAML==6.0.3
python3 lab.py test
~~~

Expect a passing rule and a rejected mutation. Open `regress()` to see which field changed. This test checks a specific design assumption without contacting a cluster.

## 2. Reproduce the experiment

Use Docker, [kind v0.33.0](https://kind.sigs.k8s.io/docs/user/quick-start/) and [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/) 1.36. Run the following once for the series if you do not already have a dedicated `suffyan-labs` cluster. Cluster creation can change your active context. The runner always targets `kind-suffyan-labs`.

~~~bash
kind create cluster --name suffyan-labs --image kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed --wait 180s --config=- <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
- role: worker
EOF
~~~

From this project directory, run the experiment once in a fresh namespace. Internet access is needed for the initial image pulls.

~~~bash
python3 lab.py run
~~~

## 3. Inspect the evidence

~~~bash
kubectl --context kind-suffyan-labs -n sa-inference-queue logs job/queue
kubectl --context kind-suffyan-labs -n sa-inference-queue get job queue -o yaml
~~~

For the burst, three requests are accepted, one is rejected and the longest wait is 100 ms. Staggering the same work removes the queue. Adding workers changes the tradeoff without changing service duration.

**If the result differs.** Sort arrivals before replay. The queue argument counts waiting requests separately from running workers. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

This is a deterministic single-pool model with fixed service time. Real inference also depends on batching, prompt length, memory pressure and client retries. The outputs illustrate the model only.

**Try a change.** Set queue to zero and vary concurrency. Plot rejected requests against maximum delay for the same arrivals.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-inference-queue` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
