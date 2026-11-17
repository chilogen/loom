# Scenario: a defect that is already fixing can still be turned down, but only by a human: an Agent can't drop it, a human can, and the timeline says who
# Checks: REQ-37 Design 7 (dropped stays reachable from fixing, by a human)
# Approved: quantuzo
from lib import *

fw = framework().resolve()
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Every card is self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("new", "defect", "a card shows a diff", "--set", "violates=REQ-1",
     "--set", "repro=./loom open → a card shows a diff, not text")
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", "FIX-1", "guard", input="- card-text.py: a card shows text, not a diff (fails before the fix)\n", env=e)
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "FIX-1", "status=fixing", env=e)
os.chdir(fw)
refused(loom, "set", "FIX-1", "status=dropped", env=e)
contains(refused(loom, "set", "FIX-1", "status=dropped", "decided_by=developer", env=e), "LOOM_GATE_BY")
contains(loom("show", "FIX-1"), "status: fixing")
loom("set", "FIX-1", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", "FIX-1"), "status: dropped")
contains(loom("history", "FIX-1"), "quantuzo")
absent(loom("next"), "FIX-1")
