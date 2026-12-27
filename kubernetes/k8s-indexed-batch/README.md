# Shard a dataset with an Indexed Job

**Kubernetes fieldwork · 18 / 25 · Data and batch processing**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/workloads/controllers/job/)

Split twelve records over four completion indexes, cap concurrency at two and verify coverage independently of Pod order.

## The engineering problem

A batch processor needs deterministic partitioning even when workers finish out of order. Worker i handles rows whose number modulo four equals i. Completion indexes identify logical work. The verifier reads the controller annotation and independently reconstructs each expected partition.

~~~mermaid
flowchart TD
  A[Twelve records] --> B[Modulo four]
  B --> C[Indexes zero and one]
  B --> D[Indexes two and three]
  C --> E[Verify logical coverage]
  D --> E
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Job/shards`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The Job uses four stable indexes with at most two desired concurrent workers.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-indexed-batch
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
kubectl --context kind-suffyan-labs -n sa-indexed-batch get job shards -o yaml
kubectl --context kind-suffyan-labs -n sa-indexed-batch get pods -l job-name=shards
kubectl --context kind-suffyan-labs -n sa-indexed-batch logs -l job-name=shards --prefix
~~~

Index zero emits 0, 4 and 8. Index three emits 3, 7 and 11. The verifier checks the whole set even though completion order is unpredictable.

**If the result differs.** Check the Job completion mode and the injected JOB_COMPLETION_INDEX variable. Inspect failed attempts separately. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

A single index can execute more than once. An external sink should deduplicate writes by dataset version and index.

**Try a change.** Increase completions to six and adjust the stride and expected partitions. Compare parallelism with total index count.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-indexed-batch` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
