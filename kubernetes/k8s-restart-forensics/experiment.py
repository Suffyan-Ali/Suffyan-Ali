"""Diagnose a container restart from previous logs."""

RULE = "The restart marker lives on emptyDir and failed containers can restart."


def contract(m):
    return (
        m["Pod/parser"]["spec"]["restartPolicy"] == "OnFailure"
        and "emptyDir" in m["Pod/parser"]["spec"]["volumes"][0]
    )


def regress(m):
    m["Pod/parser"]["spec"]["restartPolicy"] = "Never"


def run(l, check):
    def recovered():
        s = l.obj("pod/parser")["status"]["containerStatuses"][0]
        return (
            s["restartCount"] >= 1
            and s["ready"]
            and s["lastState"]["terminated"]["exitCode"] == 42
        )

    l.until("Recovered after exit code 42", recovered)
    check(
        "rejected-record" in l.k("logs", "parser", "--previous"),
        "Previous stream contains the failure",
    )
    check("recovered" in l.k("logs", "parser"), "Current stream shows recovery")
