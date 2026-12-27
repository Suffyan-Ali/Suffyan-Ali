# Keep a cold inference replica out of service

**Kubernetes fieldwork · 24 / 25 · AI infrastructure and observability**  
[Suffyan Ali](https://github.com/Suffyan-Ali) · [All 25 projects](https://github.com/Suffyan-Ali/Suffyan-Ali/blob/main/KUBERNETES.md) · [Technical reference](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

Simulate model loading with an explicit gate and verify startup, readiness and EndpointSlice membership before serving traffic.

## The engineering problem

An inference server can be running while weights are still loading. This CPU-only simulation blocks the listener until the runner releases a file gate. A startup probe prevents liveness and readiness checks from acting during initialization. Once the server responds, the test follows the endpoint all the way through a real client request.

~~~mermaid
flowchart TD
  A[Running container] --> B[Wait for load gate]
  B --> C[Startup succeeds]
  C --> D[Readiness probe]
  C --> E[Liveness probe]
  D --> F[Client receives model version]
~~~

## Read the implementation

- [lab.yaml](lab.yaml) defines `Pod/model`, `Service/predict`, `Pod/caller`.
- [experiment.py](experiment.py) contains the live assertions and a deliberately broken in-memory example. **The startup probe allows 150 seconds before repeated startup failures cause a restart.**
- [lab.py](lab.py) manages the isolated namespace, limits the wait time and stops on errors.

## 1. Run the offline test

On Ubuntu, use Python 3.10 or newer with venv and Git. If you already cloned this collection, open the project directory and skip the clone command.

~~~bash
git clone --depth 1 https://github.com/Suffyan-Ali/Suffyan-Ali.git suffyan-fieldwork
cd suffyan-fieldwork/kubernetes/k8s-model-warmup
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
kubectl --context kind-suffyan-labs -n sa-model-warmup describe pod model
kubectl --context kind-suffyan-labs -n sa-model-warmup get endpointslices -l kubernetes.io/service-name=predict -o yaml
kubectl --context kind-suffyan-labs -n sa-model-warmup exec caller -- wget -qO- http://predict/
~~~

A cold replica has no ready address. After release the client receives model-v1 and the restart counter stays at zero. Early startup probe failures can appear in Events.

**If the result differs.** Check whether the gate file exists and inspect the startup probe budget. A process that never binds its port cannot become ready. Run `python3 lab.py inspect` for workload status and recent events. Keep the failing namespace until you have captured the relevant observations.

## Design review

An HTTP fixture isolates startup behavior. A real inference readiness check should verify loaded weights and a lightweight prediction. No GPU or trained model is used.

**Try a change.** Add a second gate for readiness after startup and measure the interval between listening and serving.

## 4. Clean up

~~~bash
python3 lab.py clean
~~~

This removes the labeled `sa-model-warmup` namespace and its lab data. Clean before repeating. After the last project, `kind delete cluster --name suffyan-labs` removes the entire disposable cluster. Use it only when you no longer need anything on that cluster.
