"""Measure voluntary disruption headroom."""

RULE = "The initial budget selects the gateway and requires one healthy replica."


def contract(m):
    return m["PodDisruptionBudget/gateway"]["spec"] == {
        "minAvailable": 1,
        "selector": {"matchLabels": {"app": "gateway"}},
    }


def regress(m):
    m["PodDisruptionBudget/gateway"]["spec"]["minAvailable"] = 2


def run(l, check):
    l.ready("deployment/gateway")

    def matches(allowed):
        obj = l.obj("pdb/gateway")
        status = obj["status"]
        return (
            status["observedGeneration"] == obj["metadata"]["generation"]
            and status["currentHealthy"] == 2
            and status["disruptionsAllowed"] == allowed
        )

    l.until("One voluntary disruption available", lambda: matches(1))
    l.patch("pdb/gateway", {"spec": {"minAvailable": 2}})
    l.until("No voluntary disruption available", lambda: matches(0))
    print(l.k("get", "pdb"))
