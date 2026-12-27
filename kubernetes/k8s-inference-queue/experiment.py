"""Size an inference queue under burst traffic."""

import json
from pathlib import Path
from analysis import evaluate

HERE = Path(__file__).parent
EXPECTED = [[3, 1, 100], [4, 0, 0], [4, 0, 0], [2, 2, 0]]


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


RULE = "The replay Job has a CPU ceiling and a bounded execution deadline."


def contract(m):
    return (
        m["Job/queue"]["spec"]["template"]["spec"]["containers"][0]["resources"][
            "limits"
        ]["cpu"]
        == "250m"
        and m["Job/queue"]["spec"]["activeDeadlineSeconds"] == 180
    )


def regress(m):
    m["Job/queue"]["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"][
        "cpu"
    ] = "2"


def run(l, check):
    l.ready("job/queue")
    result = json.loads(l.k("logs", "job/queue"))
    print(result)
    check(result == EXPECTED, "Job output matches the independent expected results")
