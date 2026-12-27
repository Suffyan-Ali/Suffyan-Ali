"""Restore a verified backup into a second volume."""

import csv

RULE = "Source and recovery volumes use different claims."


def contract(m):
    return [
        v["persistentVolumeClaim"]["claimName"]
        for v in m["Pod/operator"]["spec"]["volumes"][:2]
    ] == ["source", "recovery"]


def regress(m):
    m["Pod/operator"]["spec"]["volumes"][1]["persistentVolumeClaim"][
        "claimName"
    ] = "source"


def run(l, check):
    l.ready("pod/operator")

    def sh(script):
        return l.inside("operator", "sh", "-ec", script)

    sh("printf 'id,total\n1,7\n2,13\n' > /source/ledger.csv")
    sh("tar -cf /work/backup.tar -C /source ledger.csv")

    def digest(path):
        return sh("sha256sum " + path).split()[0]

    expected = digest("/work/backup.tar")
    sh("cp /work/backup.tar /work/bad.tar && echo damage >> /work/bad.tar")
    check(digest("/work/bad.tar") != expected, "Damaged archive rejected")
    check(digest("/work/backup.tar") == expected, "Original archive matches")
    sh("tar -xf /work/backup.tar -C /recovery")
    check(
        digest("/source/ledger.csv") == digest("/recovery/ledger.csv"),
        "Restored bytes match",
    )
    rows = list(csv.DictReader(sh("cat /recovery/ledger.csv").splitlines()))
    check(
        len(rows) == 2 and sum(int(r["total"]) for r in rows) == 20,
        "Two rows and a total of 20",
    )
