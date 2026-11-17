# Scenario: in the framework repository a fixed defect lands like a done requirement: entering it gives it its own branch, and fixed squashes that branch into one commit "[FIX-n] <title>" on main and deletes it
# Checks: REQ-25 Design "loom-dev uses it for defects" (merge added to core's defect by an extension); REQ-37 Design 2 (open → fixing → fixed)
# Approved: quantuzo
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Cards are self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom(
    "new",
    "defect",
    "a card points elsewhere",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=./loom next human → expected X, saw Y",
)
loom("enter", "FIX-1")
os.chdir(Path(str(fw) + "_worktree") / "FIX-1")
assert git("branch", "--show-current").strip() == "FIX-1-a-card-points-elsewhere"
write("card.txt", "fixed\n")
git("add", "card.txt")
git("commit", "-qm", "fix the card")
git("commit", "-q", "--allow-empty", "-m", "second step")
loom("write", "FIX-1", "guard", input="- scenarios/todo/card.py")
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "FIX-1", "status=fixing")
loom("set", "FIX-1", "status=fixed", "caused_by=REQ-1")
os.chdir(fw)
assert (
    git("log", "-1", "--format=%s", "main").strip() == "[FIX-1] a card points elsewhere"
)
absent(git("log", "--format=%s", "main"), "fix the card")
git("cat-file", "-e", "main:card.txt")
refused(git, "rev-parse", "-q", "--verify", "refs/heads/FIX-1-a-card-points-elsewhere")
contains(loom("show", "FIX-1"), "merged:")
