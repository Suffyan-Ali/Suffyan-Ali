# Balance replicas across failure domains

**Kubernetes fieldwork · 12 / 25 · Scheduling and reliability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

Schedule four replicas on two workers and compute actual hostname skew from Pod placement.

## The engineering problem

Four replicas may provide little resilience if they all land on one machine. A topology constraint counts matching Pods per eligible hostname. Honoring taints excludes the control plane in this two-worker kind setup. The final assertion inspects actual bindings.

~~~mermaid
flowchart TD
  A[Four replicas] --> B[Scheduler filters eligible hosts]
  B --> C[Worker one]
  B --> D[Worker two]
  C --> E[Compare counts]
  D --> E
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Deployment/api`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **Two eligible hostnames must satisfy a hard skew of one.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-topology-spread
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
kubectl --context kind-suffyan-labs -n sa-topology-spread get pods -l app=api -o wide
kubectl --context kind-suffyan-labs -n sa-topology-spread get nodes --show-labels
~~~

Expect two placements on each worker. With two eligible hosts, four placements and an allowed difference of one, a 3 to 1 distribution fails.

**If the result differs.** Check that two workers are Ready. On a single eligible domain, minDomains changes the global minimum and can leave replicas Pending. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

This trades scheduling flexibility for a placement guarantee. Hostnames on a laptop simulate separate domains and share the same physical hardware.

**Try a change.** Use five replicas, update the total in the assertion and verify a 3 to 2 distribution.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-topology-spread` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
