# Scenario: every ledger commit says what it did with trailers (which deliverable it wrote, which kind of event, who judged); gate judgments can be listed from trailers alone; ./loom history can filter across deliverables by event and by person; commit messages hold only English and identifiers; one command writing several entries is one commit, and history folds consecutive entries of the same kind into one line
# Checks: design/two-histories.md "A ledger commit can say what it did"
# Approved: quantuzo
from lib import *
import re

framework()
loom("new", "requirement", "readable page")
loom("new", "requirement", "opens offline")
token = jget(loom("order", "REQ-1", "--as", "developer"), "token")
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card on the page is self-contained.",
    env={"LOOM_ORDER": token},
)
loom(
    "set",
    "REQ-1",
    "design_by=quantuzo",
    env={"LOOM_ORDER": token, "LOOM_GATE_BY": "quantuzo"},
)
loom("set", "REQ-2", "priority=high", env={"LOOM_GATE_BY": "quantuzo"})


def log(*args):
    return [
        line.split("\x1f")
        for line in git(
            "log",
            "refs/loom/ledger",
            "--format=%H%x1f%(trailers:key=Loom-Id,valueonly,separator=%x2c)%x1f%(trailers:key=Loom-Event,valueonly,separator=%x2c)%x1f%(trailers:key=Loom-Gate-By,valueonly,separator=%x2c)",
            *args
        ).splitlines()
    ]


first = git("rev-list", "--max-parents=0", "refs/loom/ledger").strip()
assert all(row[1] and row[2] for row in log(first + "..refs/loom/ledger"))
gates = [row for row in log() if row[2].startswith("gate")]
assert any(row[1] == "REQ-1" and row[3] == "quantuzo" for row in gates)
assert not any(row[1] == "REQ-2" for row in gates)
contains(git("log", "-1", "--format=%B", gates[0][0]), "Loom-Basis")
assert any(row[1] == "REQ-1" and row[2].startswith(("claim", "order")) for row in log())
out = loom("history", "--event", "gate")
contains(out, "REQ-1")
absent(out, "REQ-2")
out = loom("history", "--by", "quantuzo")
contains(out, "REQ-1")
contains(out, "REQ-2")
assert not re.search(r"[\u4e00-\u9fff]", git("log", "--format=%B", "refs/loom/ledger"))
n = int(git("rev-list", "--count", "refs/loom/ledger"))
loom(
    "add",
    "REQ-2",
    "said",
    "text=must be viewable offline",
    "text=must be viewable on a phone",
)
assert int(git("rev-list", "--count", "refs/loom/ledger")) == n + 1
out = loom("show", "REQ-2")
contains(out, "must be viewable offline")
contains(out, "must be viewable on a phone")
contains(git("log", "-1", "--format=%s", "refs/loom/ledger"), "add said")
contains(git("log", "-1", "--format=%B", "refs/loom/ledger"), "Loom-Entry: said")
loom("add", "REQ-2", "said", "text=bigger text")
assert int(git("rev-list", "--count", "refs/loom/ledger")) == n + 2
out = loom("history", "REQ-2")
lines = [l for l in out.splitlines() if "said" in l]
assert len(lines) == 1
contains(lines[0], "3")
