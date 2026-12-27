"""Detect fast error-budget consumption."""

import json
from pathlib import Path
from analysis import evaluate

HERE = Path(__file__).parent
EXPECTED = ["page", "hold", "unknown", "hold"]


def prepare(l):
    l.k(
        "create",
        "configmap",
        "inputs",
        "--from-file=" + str(HERE / "analysis.py"),
        "--from-file=" + str(HERE / "cases.json"),
    )


def examples(check):
    data = json.loads((HERE / "cases.json").read_text())
    check(len(data) == len(EXPECTED), "Fixture count")
    for row, want in zip(data, EXPECTED):
        result = evaluate(**row)
        check(result == want, f"{row} -> {result}")


RULE = "The batch evaluator is run to completion and has a deadline."


def contract(m):
    return (
        m["Job/budget"]["spec"]["activeDeadlineSeconds"] == 180
        and m["Job/budget"]["spec"]["template"]["spec"]["restartPolicy"] == "Never"
    )


def regress(m):
    m["Job/budget"]["spec"]["activeDeadlineSeconds"] = 0


def run(l, check):
    l.ready("job/budget")
    result = json.loads(l.k("logs", "job/budget"))
    print(result)
    check(result == EXPECTED, "Job output matches the independent expected results")
