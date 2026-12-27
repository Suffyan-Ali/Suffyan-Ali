"""Calculate HPA recommendations from CPU demand."""

from math import ceil


def desired(current, observed, target, minimum, maximum):
    """Idealized recommendation with a 10 percent tolerance and explicit bounds."""
    if min(current, target, minimum) < 1 or maximum < minimum or observed < 0:
        raise ValueError("Invalid scaling inputs")
    raw = (
        current
        if abs(observed - target) * 10 <= target
        else ceil(current * observed / target)
    )
    return max(minimum, min(maximum, raw))


def examples(check):
    for current, observed, expected in [(2, 90, 3), (3, 62, 3), (2, 400, 6), (4, 0, 2)]:
        result = desired(current, observed, 60, 2, 6)
        check(result == expected, f"{current} replicas at {observed}% -> {result}")


RULE = "The HPA targets the search Deployment with a 60 percent CPU target and bounds of two to six."


def contract(m):
    return (
        m["HorizontalPodAutoscaler/search"]["spec"]["metrics"][0]["resource"]["target"][
            "averageUtilization"
        ]
        == 60
        and m["HorizontalPodAutoscaler/search"]["spec"]["minReplicas"] == 2
        and m["HorizontalPodAutoscaler/search"]["spec"]["maxReplicas"] == 6
        and m["HorizontalPodAutoscaler/search"]["spec"]["scaleTargetRef"]["name"]
        == "search"
    )


def regress(m):
    m["HorizontalPodAutoscaler/search"]["spec"]["maxReplicas"] = 1


def run(l, check):
    l.ready("deployment/search")
    h = l.obj("hpa/search")["spec"]
    cpu = l.obj("deployment/search")["spec"]["template"]["spec"]["containers"][0][
        "resources"
    ]["requests"]["cpu"]
    check(cpu == "10m", "CPU request provides the denominator")
    target = h["metrics"][0]["resource"]["target"]["averageUtilization"]
    check(
        desired(2, 90, target, h["minReplicas"], h["maxReplicas"]) == 3,
        "Live settings imply three replicas in the 90 percent example",
    )
    print(l.k("get", "hpa"))
