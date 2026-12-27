"""Replay a scheduled task on demand."""

RULE = "The schedule is suspended, uses UTC and forbids overlapping scheduled runs."


def contract(m):
    return (
        m["CronJob/settlement"]["spec"]["suspend"]
        and m["CronJob/settlement"]["spec"]["timeZone"] == "Etc/UTC"
        and m["CronJob/settlement"]["spec"]["concurrencyPolicy"] == "Forbid"
    )


def regress(m):
    m["CronJob/settlement"]["spec"]["suspend"] = False


def run(l, check):
    l.k("create", "job", "replay", "--from=cronjob/settlement")
    l.ready("job/replay")
    record = l.k("logs", "job/replay")
    print(record)
    check(record == "batch=sample-01 rows=3 total=42", "Expected fixture receipt")
    check(
        l.obj("cronjob/settlement")["spec"]["suspend"],
        "Future scheduled executions remain paused",
    )
