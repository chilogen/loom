# Scenario: fixing a defect from its own clean workspace lands its work on main and removes that workspace instead of leaving it detached
# Checks: FIX-14; REQ-27 Design (branch lifecycle); REQ-25 Design "loom-dev uses it for defects"; REQ-37 Design 2 (open → fixing → fixed)
# Approved: quantuzo
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "self-contained cards")
loom("write", "REQ-1", "design", input="Every card is self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("new", "defect", "card repair", "--set", "violates=REQ-1",
     "--set", "repro=show a card: expected its basis, saw a link")
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
workspace = Path(order["workspace"])
branch = order["branch"]
e = {"LOOM_ORDER": order["token"]}
os.chdir(workspace)
loom("write", "FIX-1", "guard", input="- scenarios/todo/card-basis.py", env=e)
loom("set", "FIX-1", "scenario_by=quantuzo", env=dict(e, LOOM_GATE_BY="quantuzo"))
loom("set", "FIX-1", "status=fixing", env=e)
write("card.txt", "repaired\n")
git("add", "-A")
git("commit", "-qm", "card repair")
loom("set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e)
os.chdir(fw)
contains(loom("show", "FIX-1"), "status: fixed")
assert git("show", "main:card.txt") == "repaired\n"
assert not git("branch", "--list", branch).strip()
assert not workspace.exists(), f"fixed workspace remains: {workspace}"
absent(git("worktree", "list", "--porcelain"), str(workspace))
assert git("branch", "--show-current").strip() == "main"
