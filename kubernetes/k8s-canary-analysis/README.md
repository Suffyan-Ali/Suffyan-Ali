# Stop a release when a canary regresses

**Kubernetes fieldwork · 23 / 25 · AI infrastructure and observability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

Use request counts, errors and p95 latency to return a reproducible promote, hold or rollback decision.

## The engineering problem

A fast canary with three requests tells us very little. This gate first requires 500 requests on each version. It then compares the candidate with a baseline using two ceilings. An increase above 0.5 percentage points in errors or above 20 percent in p95 latency triggers rollback. Each row contains requests, errors and p95 milliseconds. The runner builds an inputs ConfigMap from the two linked files before applying the Job. Run `python3 analysis.py` to see the same calculation locally.

~~~mermaid
flowchart TD
  A[Baseline and canary] --> B{Enough samples?}
  B -->|No| C[Hold]
  B -->|Yes| D{Within both ceilings?}
  D -->|Yes| E[Promote]
  D -->|No| F[Rollback]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Job/judge`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The reviewer runs the versioned decision code with no mounted service account token.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.
- [analysis.py](analysis.py) · [cases.json](cases.json)

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-canary-analysis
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
kubectl --context kind-suffyan-labs -n sa-canary-analysis logs job/judge
kubectl --context kind-suffyan-labs -n sa-canary-analysis get job judge
~~~

The results in order are promote, hold, rollback for errors and rollback for latency. The Job succeeds if its recommendations match the expected decisions. It never modifies traffic.

**If the result differs.** Check that both p95 values use milliseconds and both samples represent similar traffic mixes. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

These deterministic thresholds do not establish statistical significance. Apply them to comparable intervals and watch for cold starts and skewed samples.

**Try a change.** Set both metrics exactly at their ceilings and decide whether equality should pass. Update cases.json and EXPECTED together.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-canary-analysis` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
