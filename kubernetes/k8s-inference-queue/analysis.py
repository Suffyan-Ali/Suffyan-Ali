"""Process a JSON list of reproducible scenarios."""

import json
import sys
from pathlib import Path


from heapq import heappush, heappop, heapreplace


def evaluate(arrivals, workers, queue, duration):
    """Return [accepted, rejected, maximum wait in ms]."""
    if (
        workers < 1
        or queue < 0
        or duration < 1
        or arrivals != sorted(arrivals)
        or any(t < 0 for t in arrivals)
    ):
        raise ValueError("Invalid replay parameters")
    free = [0] * workers
    pending = []
    waits = []
    for now in arrivals:
        while pending and pending[0] <= now:
            heappop(pending)
        if len(pending) >= workers + queue:
            continue
        start = max(now, free[0])
        finish = start + duration
        heapreplace(free, finish)
        heappush(pending, finish)
        waits.append(start - now)
    return [len(waits), len(arrivals) - len(waits), max(waits, default=0)]


if __name__ == "__main__":
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("cases.json")
    )
    rows = json.loads(path.read_text())
    print(json.dumps([evaluate(**item) for item in rows], sort_keys=True))
