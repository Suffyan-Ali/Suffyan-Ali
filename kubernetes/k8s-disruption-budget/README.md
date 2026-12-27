# Measure voluntary disruption headroom

**Kubernetes fieldwork · 11 / 25 · Scheduling and reliability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)

Compare the same two healthy replicas under two PodDisruptionBudget settings without draining a node.

## The engineering problem

A maintenance team sees two healthy Pods but cannot evict either one. A disruption budget compares current health against the required minimum. The runner checks that the controller has seen the latest generation before trusting the calculated allowance.

~~~mermaid
flowchart TD
  A[Two healthy replicas] --> B{Minimum required}
  B -->|One| C[One eviction available]
  B -->|Two| D[No eviction available]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Deployment/gateway`, `PodDisruptionBudget/gateway`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The initial budget selects the gateway and requires one healthy replica.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-disruption-budget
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
kubectl --context kind-suffyan-labs -n sa-disruption-budget get pdb gateway -o yaml
kubectl --context kind-suffyan-labs -n sa-disruption-budget get deployments,pods -l app=gateway
kubectl --context kind-suffyan-labs -n sa-disruption-budget get deployment gateway
~~~

The final budget has currentHealthy 2, desiredHealthy 2 and disruptionsAllowed 0. Both Pods should remain ready throughout.

**If the result differs.** Compare the selector with the Pod template and wait for observedGeneration to catch up. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

The eviction API respects this budget. A node failure or a direct Pod deletion can still disrupt the workload. Deployment rollout limits are separate controls.

**Try a change.** Scale to three ready Pods with the final budget and calculate the new allowance.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-disruption-budget` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
