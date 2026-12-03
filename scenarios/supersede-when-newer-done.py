# Scenario: a requirement that supersedes others takes effect only when it is done: until then the earlier one shows nothing, afterwards it shows every requirement that superseded it, while its own record and status stay as they were and a defect can still cite it; a replacement that is dropped never takes effect
# Checks: REQ-32 Design "Superseding is a third relation, written on the newer one"; "It takes effect when the newer one is done, and is computed"; "A superseded deliverable says so, and nothing else about it changes"
from lib import *
import re

fw = framework().resolve()
verify("true")


def land(title, change, supersedes=None, source=None, before_done=None):
    """One requirement from wanted to one commit on main; returns its ID."""
    id = loom("new", "requirement", title, *(["--from", source] if source else [])).split()[0]
    if supersedes:
        loom("set", id, f"supersedes={supersedes}", env={"LOOM_GATE_BY": "quantuzo"})
    order = json.loads(loom("order", id, "--as", "developer"))
    e = {"LOOM_ORDER": order["token"]}
    loom("write", id, "design", input=f"{title}.", env=e)
    loom("write", id, "scenarios", input="- scenarios/todo/x.py", env=e)
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n", env=e)
    loom("set", id, "traced=yes", env=e)
    loom(
        "set",
        id,
        "design_by=quantuzo",
        "scenarios_by=quantuzo",
        "status=building",
        env=dict(e, LOOM_GATE_BY="quantuzo"),
    )
    os.chdir(order["workspace"])
    change()
    git("add", "-A")
    git("commit", "-q", "-m", title)
    if before_done:
        before_done()
    loom("set", id, "status=done", env=e)
    os.chdir(fw)
    return id


def record(id):
    return next(Path(".ledger/requirements").glob(f"*-{id}-*.md")).read_text()


def superseded_by(id):
    """The IDs named where id's chains say what superseded it."""
    return {
        x
        for l in loom("show", id).splitlines()
        if "superseded by" in l
        for x in re.findall(r"[A-Z]+-[0-9]+", l.split("superseded by", 1)[1])
    }


land("cards are self-contained", lambda: write("cards.txt", "self-contained\n"))
before = record("REQ-1")
seen = []
land(
    "cards are grouped by gate",
    lambda: write("cards.txt", "grouped\n"),
    supersedes="REQ-1",
    before_done=lambda: seen.append(superseded_by("REQ-1")),
)
assert seen == [set()]
assert superseded_by("REQ-1") == {"REQ-2"}
contains(loom("show", "REQ-1"), "status: done")
assert record("REQ-1") == before
loom(
    "new",
    "defect",
    "cards",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=./loom next human → expected X, saw Y",
)
loom("new", "requirement", "cards are a table")
loom("set", "REQ-3", "supersedes=REQ-2", env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "REQ-3", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
assert superseded_by("REQ-2") == set()
land("cards are a list", lambda: write("cards.txt", "list\n"), supersedes="REQ-1,REQ-2")
assert superseded_by("REQ-1") == {"REQ-2", "REQ-4"}
assert superseded_by("REQ-2") == {"REQ-4"}
assert superseded_by("REQ-4") == set()
loom("check")
