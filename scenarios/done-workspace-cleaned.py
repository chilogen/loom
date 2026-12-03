# Scenario: completing a requirement lands its work on main and removes its clean worktree instead of leaving a detached workspace
# Checks: FIX-14; REQ-27 Design (requirement branch lifecycle); REQ-5 Design (dedicated workspaces)
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "completed work")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
branch = order["branch"]
e = {"LOOM_ORDER": order["token"]}
loom("write", "REQ-1", "design", input="The completed work lands on main.", env=e, cwd=workspace)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/completed-work.py", env=e, cwd=workspace)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e, cwd=workspace)
loom("set", "REQ-1", "traced=yes", env=e, cwd=workspace)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
     env=dict(e, LOOM_GATE_BY="quantuzo"), cwd=workspace)
write(workspace / "completed.txt", "completed\n")
git("add", "-A", cwd=workspace)
git("commit", "-qm", "completed work", cwd=workspace)
# Complete in the requirement workspace, then inspect from the main checkout.
loom("set", "REQ-1", "status=done", env=e, cwd=workspace)
contains(loom("show", "REQ-1"), "status: done")
assert git("show", "main:completed.txt") == "completed\n"
assert not git("branch", "--list", branch).strip()
assert not workspace.exists(), f"completed workspace remains: {workspace}"
absent(git("worktree", "list", "--porcelain"), str(workspace))
assert git("branch", "--show-current").strip() == "main"
