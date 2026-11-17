# Scenario: a requirement whose design and scenarios a human approved still can't go straight from wanted to done; it goes through building, and while building a changed design keeps it from done until a human confirms it again
# Checks: REQ-37 Design 3 (a status after a gate is entered only through the gate's to status, and not while that judgment is stale)
# Approved: quantuzo
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "readable page")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", "REQ-1", "design", input="Every judgment card is self-contained.", env=e)
loom("write", "REQ-1", "scenarios", input="- page.py: a card shows its basis text\n", env=e)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
write("page.txt", "cards\n")
git("add", "-A")
git("commit", "-qm", "page")
contains(refused(loom, "set", "REQ-1", "status=done", env=e), "building")
contains(loom("show", "REQ-1"), "status: wanted")
loom("set", "REQ-1", "status=building", env=e)
loom("write", "REQ-1", "design", input="Every judgment card is self-contained and opens offline.", env=e)
contains(refused(loom, "set", "REQ-1", "status=done", env=e), "Confirm design")
contains(loom("show", "REQ-1"), "status: building")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "REQ-1", "status=done", env=e)
os.chdir(fw)
contains(loom("show", "REQ-1"), "status: done")
