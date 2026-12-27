"""Stop a release when a canary regresses."""

import json
from pathlib import Path
from analysis import evaluate

HERE = Path(__file__).parent
EXPECTED = ["promote", "hold", "rollback", "rollback"]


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


RULE = "The reviewer runs the versioned decision code with no mounted service account token."


def contract(m):
    return (
        m["Job/judge"]["spec"]["template"]["spec"]["automountServiceAccountToken"]
        is False
        and m["Job/judge"]["spec"]["template"]["spec"]["containers"][0]["command"][-2]
        == "/input/analysis.py"
    )


def regress(m):
    m["Job/judge"]["spec"]["template"]["spec"]["automountServiceAccountToken"] = True


def run(l, check):
    l.ready("job/judge")
    result = json.loads(l.k("logs", "job/judge"))
    print(result)
    check(result == EXPECTED, "Job output matches the independent expected results")
