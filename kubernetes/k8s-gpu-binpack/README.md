# Why four free GPUs can leave a Pod Pending

**Kubernetes fieldwork · 22 / 25 · AI infrastructure and observability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)

Run a whole-GPU placement simulator as a CPU-only Job and compare node fragmentation, memory and placement order.

## The engineering problem

An inference Pod requests four whole GPUs. Two nodes with two available devices each have enough aggregate capacity but no feasible placement. A second case adds a four-device node. A third removes enough memory to prevent placement. The last case shows how a best-fit choice preserves room for a larger request. Each pair is [free devices, free GiB]. The runner builds an inputs ConfigMap from the two linked files before applying the Job. Run `python3 analysis.py` to see the same calculation locally.

~~~mermaid
flowchart TD
  A[Pod request] --> B[Filter by GPUs per node]
  B --> C[Filter by free memory]
  C --> D{Any feasible node?}
  D -->|No| E[Pending]
  D -->|Yes| F[Choose least remaining devices]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Job/placement`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The simulator needs no hardware accelerator and uses a bounded batch Job.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.
- [analysis.py](analysis.py) · [cases.json](cases.json)

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-gpu-binpack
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
kubectl --context kind-suffyan-labs -n sa-gpu-binpack logs job/placement
kubectl --context kind-suffyan-labs -n sa-gpu-binpack get pods -l job-name=placement -o wide
~~~

The first and third results are Pending. The second fits on node 0. In the final case the two-device Pod uses node 1, leaving node 0 for the four-device Pod. Node numbers are zero based.

**If the result differs.** Check the units in cases.json. Free devices mean unallocated integer resources in this model, independent of utilization percentages. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

The best-fit rule is an explicit teaching heuristic. It omits topology, taints, plugins, preemption, GPU sharing and dynamic allocation. The real Job runs on CPU and does not measure hardware performance.

**Try a change.** Reverse the Pod order and implement first fit. Compare stranded devices after each assignment.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-gpu-binpack` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
