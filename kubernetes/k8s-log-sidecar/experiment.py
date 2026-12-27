"""Correlate application events through a sidecar."""

RULE = "Both containers mount the same volume and the collector mount is read-only."


def contract(m):
    return (
        m["Pod/orders"]["spec"]["containers"][0]["volumeMounts"][0]["name"]
        == m["Pod/orders"]["spec"]["containers"][1]["volumeMounts"][0]["name"]
        == "work"
        and m["Pod/orders"]["spec"]["containers"][1]["volumeMounts"][0]["readOnly"]
    )


def regress(m):
    m["Pod/orders"]["spec"]["containers"][1]["volumeMounts"][0]["readOnly"] = False


def run(l, check):
    l.ready("pod/orders")

    def lines():
        return l.k("logs", "orders", "-c", "collector").splitlines()

    l.until(
        "Initial request visible", lambda: "request=ord-72 status=accepted" in lines()
    )
    l.k(
        "exec",
        "orders",
        "-c",
        "orders",
        "--",
        "sh",
        "-c",
        'echo "request=ord-72 status=packed" >> /work/events',
    )
    l.until("Second state visible", lambda: "request=ord-72 status=packed" in lines())
    check(
        [line.split()[-1] for line in lines() if line.startswith("request=ord-72 ")]
        == ["status=accepted", "status=packed"],
        "Order events preserved",
    )
