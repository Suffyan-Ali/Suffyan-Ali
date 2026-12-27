# Diagnose a container restart from previous logs

**Kubernetes fieldwork · 15 / 25 · Scheduling and reliability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/cluster-administration/logging/)

Trigger one controlled exit, recover on the next start and correlate the previous log with the termination record.

## The engineering problem

A parser is healthy now but a restart counter changed. The first process writes a marker, logs the rejected record and exits with code 42. The next process sees the same emptyDir and stays alive. The original failure survives in the previous container log.

~~~mermaid
flowchart TD
  A[First attempt] --> B[Write retry marker]
  B --> C[Exit 42]
  C --> D[Kubelet restart]
  B --> E[Marker found]
  D --> E
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Pod/parser`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The restart marker lives on emptyDir and failed containers can restart.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-restart-forensics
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
kubectl --context kind-suffyan-labs -n sa-restart-forensics logs parser --previous
kubectl --context kind-suffyan-labs -n sa-restart-forensics logs parser
kubectl --context kind-suffyan-labs -n sa-restart-forensics describe pod parser
~~~

Expect rejected-record in the previous log, recovered in the current log and exit code 42 in lastState. One intentional failure demonstrates a restart without depending on a long backoff.

**If the result differs.** Wait for a replacement container inside the same Pod. Replacing the entire Pod loses the original emptyDir. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

Previous logs are short-lived. Export logs and correlate them with Pod UID and container name for incident investigations.

**Try a change.** Change the application exit code and adjust the assertion to distinguish an application failure from a signal.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-restart-forensics` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
