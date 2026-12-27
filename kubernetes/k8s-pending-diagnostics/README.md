# Recover an unschedulable workload

**Kubernetes fieldwork · 13 / 25 · Scheduling and reliability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)

Trace a Pending Pod to a missing node label and remove the constraint from the owning Deployment.

## The engineering problem

The image is valid but there is no assigned node. Reading PodScheduled separates scheduler failures from later failures such as an image pull. The lab prints the original scheduler condition before changing the owning Deployment, which creates a replacement template.

~~~mermaid
flowchart TD
  A[Deployment] --> B[Pending Pod]
  B --> C{PodScheduled reason}
  C -->|No matching tier| D[Repair template]
  D --> E[Available replica]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Deployment/processor`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The initial template deliberately selects an absent node tier.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-pending-diagnostics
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
kubectl --context kind-suffyan-labs -n sa-pending-diagnostics get events --sort-by=.metadata.creationTimestamp
kubectl --context kind-suffyan-labs -n sa-pending-diagnostics get pods -o wide
kubectl --context kind-suffyan-labs -n sa-pending-diagnostics rollout history deployment/processor
~~~

The runner captures an Unschedulable message referencing a selector or affinity. The replacement should show a node name. Events for the original Pod may remain visible.

**If the result differs.** Ensure no worker already has the synthetic unavailable tier. A Pending Pod with a node assigned needs a different investigation. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

Remove a placement requirement only when it is optional. For a hardware or compliance requirement, supply a matching node instead.

**Try a change.** Change the selector to an existing hostname and confirm how that changes the failure expectation.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-pending-diagnostics` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
