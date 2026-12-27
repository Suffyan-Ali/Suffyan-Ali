# Calculate HPA recommendations from CPU demand

**Kubernetes fieldwork · 14 / 25 · Scheduling and reliability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)

Test four CPU scenarios against a bounded scaling model and inspect the live autoscaler target.

## The engineering problem

For a workload with a 10m CPU request, an average of 9m is 90 percent utilization. With two replicas and a 60 percent target, the simplified calculation is ceil(2 × 90 / 60) = 3. The function also exercises tolerance, minimum and maximum capacity.

~~~mermaid
flowchart TD
  A[Average CPU relative to requests] --> B{Outside tolerance?}
  B -->|Yes| C[Round up ratio]
  B -->|No| D[Keep current count]
  C --> E[Apply bounds]
  D --> E
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Deployment/search`, `HorizontalPodAutoscaler/search`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The HPA targets the search Deployment with a 60 percent CPU target and bounds of two to six.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-hpa-planner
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
kubectl --context kind-suffyan-labs -n sa-hpa-planner get hpa search
kubectl --context kind-suffyan-labs -n sa-hpa-planner describe hpa search
kubectl --context kind-suffyan-labs -n sa-hpa-planner get deployment search -o yaml
~~~

On standard kind, metrics may show unknown because no resource metrics provider is installed. The live assertion verifies the API configuration. The four scaling decisions use explicit sample values.

**If the result differs.** Check the CPU request and metrics.k8s.io availability before interpreting missing metrics as low demand. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

The real controller also considers missing metrics, readiness, scaling policies and stabilization windows. This calculator makes no claim of live scaling.

**Try a change.** Change the request to 20m while holding usage at 9m. Calculate the new utilization and bounded recommendation.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-hpa-planner` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
