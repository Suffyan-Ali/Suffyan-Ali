"""Keep a cold inference replica out of service."""

RULE = "The startup probe allows 150 seconds before repeated startup failures cause a restart."


def contract(m):
    return (
        m["Pod/model"]["spec"]["containers"][0]["startupProbe"]["periodSeconds"]
        * m["Pod/model"]["spec"]["containers"][0]["startupProbe"]["failureThreshold"]
        == 150
    )


def regress(m):
    m["Pod/model"]["spec"]["containers"][0]["startupProbe"]["failureThreshold"] = 1


def run(l, check):
    def cold():
        s = l.obj("pod/model")["status"]["containerStatuses"][0]
        return "running" in s["state"] and not s["ready"] and not s.get("started")

    def ready_addresses():
        return [
            a
            for sl in l.obj(
                "endpointslices", "-l", "kubernetes.io/service-name=predict"
            )["items"]
            for e in sl.get("endpoints", [])
            if e["conditions"].get("ready")
            for a in e["addresses"]
        ]

    l.until("Container running before warmup", cold)
    check(not ready_addresses(), "No eligible backend yet")
    l.inside("model", "touch", "/work/load")
    l.ready("pod/model", "pod/caller")
    l.until(
        "Model is a ready endpoint",
        lambda: l.obj("pod/model")["status"]["podIP"] in ready_addresses(),
    )
    l.until(
        "Service returns the model version",
        lambda: l.inside("caller", "wget", "-T", "3", "-qO-", "http://predict/")
        == "model-v1",
    )
    check(
        l.obj("pod/model")["status"]["containerStatuses"][0]["restartCount"] == 0,
        "No premature restart",
    )
