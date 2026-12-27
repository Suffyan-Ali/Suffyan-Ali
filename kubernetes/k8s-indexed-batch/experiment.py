"""Shard a dataset with an Indexed Job."""

RULE = "The Job uses four stable indexes with at most two desired concurrent workers."


def contract(m):
    return all(
        m["Job/shards"]["spec"][k] == v
        for k, v in {
            "completionMode": "Indexed",
            "completions": 4,
            "parallelism": 2,
        }.items()
    )


def regress(m):
    m["Job/shards"]["spec"]["completionMode"] = "NonIndexed"


def run(l, check):
    l.ready("job/shards")
    seen = {}
    for p in l.obj("pods", "-l", "job-name=shards")["items"]:
        if p["status"]["phase"] != "Succeeded":
            continue
        index = int(
            p["metadata"]["annotations"]["batch.kubernetes.io/job-completion-index"]
        )
        values = [
            tuple(map(int, row.split(",")))
            for row in l.k("logs", p["metadata"]["name"]).splitlines()
        ]
        check(
            values == [(index, n) for n in range(index, 12, 4)],
            f"Correct records for shard {index}",
        )
        seen[index] = values
    check(
        sorted(v for rows in seen.values() for _, v in rows) == list(range(12)),
        "All twelve logical records accounted for",
    )
