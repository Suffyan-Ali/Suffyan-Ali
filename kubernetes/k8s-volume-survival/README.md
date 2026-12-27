# Prove data survives Pod replacement

**Kubernetes fieldwork · 16 / 25 · Data and batch processing**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

Write a unique receipt to a persistent volume, replace its writer and compare the receipt and claim identity.

## The engineering problem

A successful remount alone cannot prove that data survived. The writer stores a unique value before it is removed. The runner recreates the Pod against the existing claim and checks the data, the old claim UID and the new Pod UID.

~~~mermaid
flowchart TD
  A[First writer] --> B[Ledger PVC]
  A --> C[Replace Pod]
  C --> D[Second writer]
  B --> D
  D --> E[Compare receipt]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `PersistentVolumeClaim/ledger`, `Pod/writer`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The work directory uses a named claim with single-node write access.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-volume-survival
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
kubectl --context kind-suffyan-labs -n sa-volume-survival get pvc ledger -o wide
kubectl --context kind-suffyan-labs -n sa-volume-survival describe pod writer
kubectl --context kind-suffyan-labs -n sa-volume-survival exec writer -- cat /work/receipt
~~~

Expect a bound claim and three successful identity and data checks. The exact receipt is generated during each run.

**If the result differs.** Inspect the default StorageClass, PVC events and volume node affinity. A local-path volume can require the original worker. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

ReadWriteOnce limits mounting to one node, which can still host multiple Pods. This exercise does not test node loss. Namespace cleanup deletes the claim.

**Try a change.** Substitute an emptyDir in a separate copy and predict which evidence would fail after replacing the writer.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-volume-survival` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
