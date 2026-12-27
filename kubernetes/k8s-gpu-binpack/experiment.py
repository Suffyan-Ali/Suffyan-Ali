"""Why four free GPUs can leave a Pod Pending."""

import json
from pathlib import Path
from analysis import evaluate

HERE = Path(__file__).parent
EXPECTED = [["Pending"], [0], ["Pending"], [1, 0]]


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


RULE = "The simulator needs no hardware accelerator and uses a bounded batch Job."


def contract(m):
    return (
        "nvidia.com/gpu"
        not in m["Job/placement"]["spec"]["template"]["spec"]["containers"][0][
            "resources"
        ]["limits"]
        and m["Job/placement"]["spec"]["backoffLimit"] == 1
    )


def regress(m):
    m["Job/placement"]["spec"]["template"]["spec"]["containers"][0]["resources"][
        "limits"
    ]["nvidia.com/gpu"] = 1


def run(l, check):
    l.ready("job/placement")
    result = json.loads(l.k("logs", "job/placement"))
    print(result)
    check(result == EXPECTED, "Job output matches the independent expected results")
