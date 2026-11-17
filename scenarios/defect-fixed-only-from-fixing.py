# Scenario: in the framework repository a defect whose guard is approved still can't go straight from open to fixed; it goes through fixing, and from there lands when all scenarios pass
# Checks: REQ-37 Design 3 (a status after a gate is entered only through the gate's to status) and 2 (fixed after the guard gate)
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
contains(refused(loom, "set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e), "fixing")
contains(loom("show", "FIX-1"), "status: open")
loom("set", "FIX-1", "status=fixing", env=e)
write("card.txt", "repaired\n")
git("add", "-A")
git("commit", "-qm", "card repair")
loom("set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e)
os.chdir(fw)
contains(loom("show", "FIX-1"), "status: fixed")
assert git("show", "main:card.txt") == "repaired\n"
