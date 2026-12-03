# Scenario: what is superseded is a human's judgment, and only something already done can be: an Agent filling the field without naming who decided is refused and told how, naming the human it goes through and the ledger says who; a deliverable that isn't done, or doesn't exist, can't be named
# Checks: REQ-32 Design "Only what is done can be superseded, and a human decides it"
from lib import *

fw = framework().resolve()
verify("true")
human = {"LOOM_GATE_BY": "quantuzo"}
loom("new", "requirement", "cards are self-contained")
loom("new", "requirement", "cards are grouped by gate")
refused(loom, "set", "REQ-2", "supersedes=REQ-1", env=human)
refused(loom, "set", "REQ-2", "supersedes=REQ-9", env=human)
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
loom("write", "REQ-1", "design", input="Cards are self-contained.", env=e)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/x.py", env=e)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", "REQ-1", "traced=yes", env=e)
loom(
    "set",
    "REQ-1",
    "design_by=quantuzo",
    "scenarios_by=quantuzo",
    "status=building",
    env=dict(e, **human),
)
refused(loom, "set", "REQ-2", "supersedes=REQ-1", env=human)
os.chdir(order["workspace"])
write("cards.txt", "self-contained\n")
git("add", "-A")
git("commit", "-q", "-m", "cards")
loom("set", "REQ-1", "status=done", env=e)
os.chdir(fw)
contains(refused(loom, "set", "REQ-2", "supersedes=REQ-1"), "LOOM_GATE_BY")
refused(loom, "new", "requirement", "cards are a table", "--set", "supersedes=REQ-1")


def names(id, target):
    return any("supersedes" in l and target in l for l in loom("show", id).splitlines())


assert not names("REQ-2", "REQ-1")
loom("set", "REQ-2", "supersedes=REQ-1", env=human)
assert names("REQ-2", "REQ-1")
contains(loom("history", "REQ-2"), "quantuzo")
loom("check")
