# Replay a scheduled task on demand

**Kubernetes fieldwork · 19 / 25 · Data and batch processing**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)

Create a one-off Job from a suspended UTC CronJob and verify its output without waiting for the clock.

## The engineering problem

A missed nightly task needs a controlled replay. The CronJob holds a template and an explicit UTC schedule. A manual Job copies the current template without resuming the schedule. The fixture prints a fixed receipt so readers can focus on the controller boundary.

~~~mermaid
flowchart TD
  A[CronJob template] --> B{Start source}
  B -->|Suspended clock| C[No scheduled execution]
  B -->|Manual copy| D[Replay Job]
  D --> E[Check receipt]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `CronJob/settlement`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The schedule is suspended, uses UTC and forbids overlapping scheduled runs.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-cron-replay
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
kubectl --context kind-suffyan-labs -n sa-cron-replay get cronjob settlement
kubectl --context kind-suffyan-labs -n sa-cron-replay get job replay
kubectl --context kind-suffyan-labs -n sa-cron-replay logs job/replay
~~~

The CronJob still shows SUSPEND True. The separate replay Job finishes once and prints the sample batch ID, row count and total.

**If the result differs.** Inspect the copied Pod template and the Job events. A manual Job needs a unique name for each replay. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

Forbid governs executions managed by that CronJob. A manual replay can overlap another run. Use a business key and a transactional sink for real settlements.

**Try a change.** Change the template text after creating replay and inspect the existing Job to see when the template was copied.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-cron-replay` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
