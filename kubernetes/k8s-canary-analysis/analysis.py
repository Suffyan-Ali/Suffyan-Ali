"""Process a JSON list of reproducible scenarios."""

import json
import sys
from pathlib import Path


from fractions import Fraction


def evaluate(stable, candidate):
    for count, errors, p95 in (stable, candidate):
        if not 0 <= errors <= count or p95 <= 0:
            raise ValueError("Invalid metrics")
    n, e, t = stable
    a, b, c = candidate
    if min(n, a) < 500:
        return "hold"
    error_regression = Fraction(b, a) - Fraction(e, n) > Fraction(5, 1000)
    slow = c * 100 > t * 120
    return "rollback" if error_regression or slow else "promote"


if __name__ == "__main__":
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("cases.json")
    )
    rows = json.loads(path.read_text())
    print(json.dumps([evaluate(**item) for item in rows], sort_keys=True))
