# Correlate application events through a sidecar

**Kubernetes fieldwork · 20 / 25 · Data and batch processing**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/cluster-administration/logging/)

Write a structured event to a shared volume and prove a separate collector emits the same request ID to stdout.

## The engineering problem

A legacy service writes a file while the logging agent expects a container stream. A second container tails the same emptyDir through a read-only mount. The runner appends a new event in the writer and checks the collector stream for the original correlation ID.

~~~mermaid
flowchart TD
  A[Orders process] --> B[Shared event file]
  B --> C[Read-only collector]
  C --> D[Container stdout]
  D --> E[Match request ID]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Pod/orders`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **Both containers mount the same volume and the collector mount is read-only.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-log-sidecar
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
kubectl --context kind-suffyan-labs -n sa-log-sidecar logs orders -c collector
kubectl --context kind-suffyan-labs -n sa-log-sidecar exec orders -c orders -- cat /work/events
kubectl --context kind-suffyan-labs -n sa-log-sidecar get pod orders -o wide
~~~

The collector must report accepted followed by packed for ord-72. Select the collector explicitly because this Pod has two ordinary containers.

**If the result differs.** Check the file path on both mounts and ensure the collector has permission to read the application output. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

Tailing from line one may duplicate records on collector restarts. Real collectors track offsets and handle rotation. Prefer direct stdout for new applications.

**Try a change.** Append another request ID and filter only its events. Think about how to handle rotation and restarts.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-log-sidecar` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
