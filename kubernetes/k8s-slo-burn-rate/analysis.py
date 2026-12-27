"""Process a JSON list of reproducible scenarios."""

import json
import sys
from pathlib import Path


from fractions import Fraction


def evaluate(short, long):
    rates = []
    for errors, total in [short, long]:
        if not 0 <= errors <= total:
            raise ValueError("invalid event counts")
        if total == 0:
            return "unknown"
        rates.append(Fraction(errors * 1000, total))
    return "page" if min(rates) >= Fraction(144, 10) else "hold"


if __name__ == "__main__":
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("cases.json")
    )
    rows = json.loads(path.read_text())
    print(json.dumps([evaluate(**item) for item in rows], sort_keys=True))
