[Profile](./README.md) / Kubernetes scheduling

# Four GPUs are free. Why is the Pod still Pending?

One Pod needs four GPUs. Two nodes each have two available. Kubernetes places a Pod on a single node, so the free GPUs on those nodes cannot be combined to meet that request.

| Available on node A | Available on node B | GPUs per Pod | Pods requested | Pods that fit |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 2 | 4 | 1 | 0 |
| 4 | 0 | 4 | 1 | 1 |
| 2 | 2 | 2 | 2 | 2 |

The last row describes a different application design. Running two workers requires software that can split the work between them.

## Reproduce the placement check

Run the [Python tool](./gpu_fit.py) from the repository root. It uses the standard library and works offline without a GPU or cluster.

```bash
python3 gpu_fit.py --gpus 4 a=2 b=2
```

```text
FRAGMENTED | 4 free GPUs | 4 GPUs per Pod
a: 2 free, Pod slots = 0
b: 2 free, Pod slots = 0
Maximum Pods: 0 | Requested: 1 | Unplaced: 1
```

That first command intentionally exits with code 1. Compare the other layouts, then run the [tests](./test_gpu_fit.py).

```bash
python3 gpu_fit.py --gpus 4 a=4 b=0
python3 gpu_fit.py --gpus 2 --replicas 2 --json a=2 b=2
python3 -m unittest -v test_gpu_fit
```

For each node, count how many whole Pods fit, then add those counts. The tool returns 0 for a fit, 1 for a shortage or fragmentation, and 2 for invalid input. It assumes identical Pods, eligible nodes, exclusive GPUs of one resource type and no preemption.

## Check the real workload

1. Run `kubectl describe pod <pod> -n <namespace>`. Look for a `FailedScheduling` event that reports insufficient GPU resources. A Pending Pod may also be waiting for storage or image downloads.
2. Check the actual GPU request. In this single-container example Kubernetes copies the limit into the request when the request is omitted.

   ```yaml
   resources:
     limits:
       nvidia.com/gpu: 4
   ```

3. Run `kubectl describe node <node>` on each candidate. Compare its allocatable GPU count with existing resource requests. A low utilization reading alone does not establish available capacity.
4. If no node fits, make capacity available on one compatible node or add a suitable worker. If a node does fit, check CPU, memory, node affinity, taints and volume constraints. Verify the assignment with `kubectl get pod <pod> -n <namespace> -o wide`.

[GPU resources](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/) · [Kubernetes scheduling](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)
