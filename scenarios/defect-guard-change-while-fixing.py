# Scenario: when a defect's Guard section changes while it's fixing, the approval card comes back and the defect can't be fixed until a human approves the guard again
# Checks: REQ-37 Design 6 (a guard change while fixing holds fixed until re-approved) and 3 (not while that judgment is stale)
# Approved: quantuzo
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Every card is self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("new", "defect", "a card points elsewhere", "--set", "violates=REQ-1",
     "--set", "repro=./loom next human → expected the text, saw a link")
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", "FIX-1", "guard", input="- card-basis.py: a card shows its basis text (fails before the fix)\n", env=e)
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "FIX-1", "status=fixing", env=e)
write("card.txt", "repaired\n")
git("add", "-A")
git("commit", "-qm", "card repair")
absent(loom("next", "human"), "FIX-1")
loom("write", "FIX-1", "guard", input="- card-basis.py: a card shows its basis text, scenarios too (fails before the fix)\n", env=e)
out = loom("next", "human")
contains(out, "Approve guarding scenario: the basis changed")
contains(out, "FIX-1")
contains(refused(loom, "set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e), "Approve guarding scenario")
contains(loom("show", "FIX-1"), "status: fixing")
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
absent(loom("next", "human"), "FIX-1")
loom("set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e)
os.chdir(fw)
contains(loom("show", "FIX-1"), "status: fixed")
