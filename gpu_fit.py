"""Estimate placement capacity for identical Pods using available GPUs per node."""

import argparse
import json
import re
from typing import Dict


def capacity(nodes: Dict[str, int], gpus: int, replicas: int) -> dict:
    """Assume eligible nodes, a single GPU resource type and no sharing."""
    if not nodes or not all(type(v) is int and v >= 0 for v in nodes.values()):
        raise ValueError("Supply at least one node with a non-negative GPU count.")
    if any(type(v) is not int or v < 1 for v in (gpus, replicas)):
        raise ValueError("GPUs per Pod and replica count must be positive integers.")

    slots = {node: free // gpus for node, free in nodes.items()}
    total = sum(nodes.values())
    possible = sum(slots.values())
    if possible >= replicas:
        status = "FIT"
    elif total < gpus * replicas:
        status = "SHORTAGE"
    else:
        status = "FRAGMENTED"

    return {
        "status": status,
        "free_gpus": total,
        "gpus_per_pod": gpus,
        "requested_pods": replicas,
        "slots_by_node": slots,
        "max_pods": possible,
        "unplaced_pods": max(0, replicas - possible),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpus", type=int, required=True, help="whole GPUs per Pod")
    parser.add_argument("--replicas", type=int, default=1, help="number of identical Pods")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    parser.add_argument("nodes", metavar="NODE=FREE", nargs="+",
                        help="free GPUs after existing requests, e.g. worker-a=2")
    args = parser.parse_args()

    nodes = {}
    for entry in args.nodes:
        match = re.fullmatch(r"([a-zA-Z0-9][a-zA-Z0-9_.-]*)=([0-9]+)", entry)
        if not match:
            parser.error(f"expected NODE=FREE, received {entry!r}")
        node, count = match.groups()
        if node in nodes:
            parser.error(f"duplicate node {node!r}")
        try:
            nodes[node] = int(count)
        except ValueError:
            parser.error(f"invalid count for {node!r}")

    try:
        report = capacity(nodes, args.gpus, args.replicas)
    except ValueError as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        print(f"{report['status']} | {report['free_gpus']} free GPUs | "
              f"{args.gpus} GPUs per Pod")
        for name, slots in report["slots_by_node"].items():
            print(f"{name}: {nodes[name]} free, Pod slots = {slots}")
        print(f"Maximum Pods: {report['max_pods']} | "
              f"Requested: {args.replicas} | Unplaced: {report['unplaced_pods']}")
    return 0 if report["status"] == "FIT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
