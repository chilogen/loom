# Scenario: in the framework repository a defect's order is taken and its guard written while it's open, but it can't enter fixing until a human approves the guard; once approved it does
# Checks: REQ-37 Design 1, 2, 4 (fixing declared by core; the guard gate sits on open → fixing; taking the order isn't refused while open)
# Approved: quantuzo
from lib import *

framework()
verify("true")
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Every card is self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("new", "defect", "a card points elsewhere", "--set", "violates=REQ-1",
     "--set", "repro=./loom next human → expected the text, saw a link")
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
contains(loom("show", "FIX-1"), "owner: developer")
contains(loom("show", "FIX-1"), "status: open")
loom("write", "FIX-1", "guard", input="- card-basis.py: a card shows its basis text (fails before the fix)\n", env=e)
contains(refused(loom, "set", "FIX-1", "status=fixing", env=e), "scenario_by")
contains(loom("show", "FIX-1"), "status: open")
contains(loom("next", "human"), "FIX-1")
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", "FIX-1"), "status: open")
loom("set", "FIX-1", "status=fixing", env=e)
contains(loom("show", "FIX-1"), "status: fixing")
contains(loom("show", "FIX-1"), "owner: developer")
absent(loom("next", "human"), "FIX-1")
