"""Prove data survives Pod replacement."""

import uuid
from pathlib import Path

RULE = "The work directory uses a named claim with single-node write access."


def contract(m):
    return m["Pod/writer"]["spec"]["volumes"][0]["persistentVolumeClaim"][
        "claimName"
    ] == "ledger" and m["PersistentVolumeClaim/ledger"]["spec"]["accessModes"] == [
        "ReadWriteOnce"
    ]


def regress(m):
    m["Pod/writer"]["spec"]["volumes"][0]["persistentVolumeClaim"][
        "claimName"
    ] = "other"


def run(l, check):
    l.ready("pod/writer")
    uid = l.obj("pod/writer")["metadata"]["uid"]
    claim = l.obj("pvc/ledger")["metadata"]["uid"]
    receipt = uuid.uuid4().hex
    l.inside("writer", "sh", "-c", "echo " + receipt + " > /work/receipt")
    l.k("delete", "pod/writer", "--wait=true")
    l.k("apply", "-f", str(Path(__file__).with_name("lab.yaml")))
    l.ready("pod/writer")
    check(uid != l.obj("pod/writer")["metadata"]["uid"], "New writer UID")
    check(claim == l.obj("pvc/ledger")["metadata"]["uid"], "Original claim UID")
    check(
        l.inside("writer", "cat", "/work/receipt") == receipt,
        "Original receipt recovered",
    )
