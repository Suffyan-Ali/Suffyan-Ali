"""Recover an unschedulable workload."""

RULE = "The initial template deliberately selects an absent node tier."


def contract(m):
    return m["Deployment/processor"]["spec"]["template"]["spec"].get(
        "nodeSelector"
    ) == {"labs.suffyan.dev/tier": "unavailable"}


def regress(m):
    m["Deployment/processor"]["spec"]["template"]["spec"]["nodeSelector"] = {}


def run(l, check):
    def reason():
        p = l.obj("pods", "-l", "app=processor")["items"][0]
        for c in p["status"].get("conditions", []):
            if c["type"] == "PodScheduled" and c.get("reason") == "Unschedulable":
                print(c["message"])
                return (
                    "selector" in c["message"].lower()
                    or "affinity" in c["message"].lower()
                )
        return False

    l.until("Scheduler identified an unmatched constraint", reason)
    l.patch(
        "deployment/processor", {"spec": {"template": {"spec": {"nodeSelector": None}}}}
    )
    l.ready("deployment/processor")
    check(
        l.obj("deployment/processor")["status"]["availableReplicas"] == 1,
        "Replacement available",
    )
