# Detect fast error-budget consumption

**Kubernetes fieldwork · 21 / 25 · AI infrastructure and observability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/cluster-administration/observability/)

Run a two-window SLO evaluator as a Kubernetes Job and separate sustained failures from a short spike.

## The engineering problem

For a 99.9 percent objective, one error in a thousand is the allowance. A 2 percent error rate spends that allowance at 20 times the sustainable rate. This example alerts only when both a five-minute window and an hour exceed or equal 14.4 times the allowance. A zero denominator produces an unknown decision. The runner builds an inputs ConfigMap from the two linked files before applying the Job. Run `python3 analysis.py` to see the same calculation locally.

~~~mermaid
flowchart TD
  A[Five-minute counts] --> C[Normalize by error budget]
  B[One-hour counts] --> C
  C --> D{Both at least 14.4x?}
  D -->|Yes| E[Page]
  D -->|No| F[Hold]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Job/budget`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The batch evaluator is run to completion and has a deadline.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.
- [analysis.py](analysis.py) · [cases.json](cases.json)

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-slo-burn-rate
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
kubectl --context kind-suffyan-labs -n sa-slo-burn-rate logs job/budget
kubectl --context kind-suffyan-labs -n sa-slo-burn-rate get job budget -o yaml
~~~

The sustained case pages. A short spike alone holds. Missing traffic produces unknown, so an empty measurement cannot be reported as a success.

**If the result differs.** Check that errors and total requests are from the same interval and that the counts are increments rather than raw cumulative counters. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

The windows and threshold illustrate a policy. Evaluate business impact and minimum sample size before sending real notifications. No alert is sent here.

**Try a change.** Add a boundary case with 144 errors per 10000 requests in both windows, then update the expected results.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-slo-burn-rate` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
