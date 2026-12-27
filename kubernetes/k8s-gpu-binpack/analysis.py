"""Process a JSON list of reproducible scenarios."""

import json
import sys
from pathlib import Path


def evaluate(nodes, pods):
    free = [list(row) for row in nodes]
    if any(
        len(r) != 2 or any(type(n) != int or n < 0 for n in r) for r in [*free, *pods]
    ):
        raise ValueError("Expected nonnegative integer GPU and GiB pairs")
    result = []
    for devices, memory in pods:
        if not devices or not memory:
            raise ValueError("A workload needs devices and memory")
        candidates = [
            (g - devices, m - memory, i)
            for i, (g, m) in enumerate(free)
            if g >= devices and m >= memory
        ]
        if not candidates:
            result.append("Pending")
            continue
        g, m, i = min(candidates)
        free[i] = [g, m]
        result.append(i)
    return result


if __name__ == "__main__":
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("cases.json")
    )
    rows = json.loads(path.read_text())
    print(json.dumps([evaluate(**item) for item in rows], sort_keys=True))
