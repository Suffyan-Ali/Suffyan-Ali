# Restore a verified backup into a second volume

**Kubernetes fieldwork · 17 / 25 · Data and batch processing**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/concepts/storage/volumes/)

Archive synthetic ledger records, catch an intentionally damaged copy and verify a restore on a separate PVC.

## The engineering problem

A backup command can succeed while recovery fails. This drill keeps source and destination separate, tests a corrupted copy against the original digest and then restores the intact archive. The final assertion verifies a business invariant in addition to the file hash.

~~~mermaid
flowchart TD
  A[Source claim] --> B[Archive]
  B --> C{Digest matches?}
  C -->|No| D[Reject copy]
  C -->|Yes| E[Restore to new claim]
  E --> F[Check row count and total]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `PersistentVolumeClaim/source`, `PersistentVolumeClaim/recovery`, `Pod/operator`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **Source and recovery volumes use different claims.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-restore-drill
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
kubectl --context kind-suffyan-labs -n sa-restore-drill get pvc
kubectl --context kind-suffyan-labs -n sa-restore-drill exec operator -- sha256sum /source/ledger.csv /recovery/ledger.csv
kubectl --context kind-suffyan-labs -n sa-restore-drill exec operator -- cat /recovery/ledger.csv
~~~

The two files must match, contain two data rows and total 20. The intentionally damaged archive should have a different digest.

**If the result differs.** Look for two bound claims and verify both mount paths from the operator Pod. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

Both claims and the scratch archive share a failure domain. A production backup needs separate storage, retention, consistent snapshots and independently recorded integrity metadata.

**Try a change.** Change one amount in the restored CSV and compare a row-count-only check with checksum and total validation.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-restore-drill` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
