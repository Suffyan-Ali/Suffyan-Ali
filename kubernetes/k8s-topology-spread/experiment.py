"""Balance replicas across failure domains."""

from collections import Counter

RULE = "Two eligible hostnames must satisfy a hard skew of one."


def contract(m):
    return m["Deployment/api"]["spec"]["template"]["spec"]["topologySpreadConstraints"][
        0
    ] == {
        "maxSkew": 1,
        "minDomains": 2,
        "topologyKey": "kubernetes.io/hostname",
        "whenUnsatisfiable": "DoNotSchedule",
        "labelSelector": {"matchLabels": {"app": "api"}},
        "nodeTaintsPolicy": "Honor",
    }


def regress(m):
    m["Deployment/api"]["spec"]["template"]["spec"]["topologySpreadConstraints"][0][
        "whenUnsatisfiable"
    ] = "ScheduleAnyway"


def run(l, check):
    l.ready("deployment/api")
    items = l.obj("pods", "-l", "app=api")["items"]
    counts = Counter(p["spec"]["nodeName"] for p in items)
    print(dict(counts))
    check(len(counts) == 2 and sum(counts.values()) == 4, "Four Pods on two workers")
    check(max(counts.values()) - min(counts.values()) <= 1, "Skew at most one")
