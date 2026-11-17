# Scenario: dropping a requirement with a clean worktree removes that workspace and hides the branch while preserving its committed work in the archive
# Checks: FIX-14; REQ-27 Design "A dropped requirement's branch is kept out of sight"
# Approved: quantuzo
from lib import *

fw = framework().resolve()
loom("new", "requirement", "discarded exploration")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
branch = order["branch"]
write(workspace / "exploration.txt", "keep this committed exploration\n")
git("add", "exploration.txt", cwd=workspace)
git("commit", "-qm", "exploration", cwd=workspace)
tip = git("rev-parse", "HEAD", cwd=workspace).strip()
# Do not manually detach the branch: normal completion owns its cleanup.
loom("set", "REQ-1", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", "REQ-1"), "status: dropped")
assert git("rev-parse", "refs/loom/archive/" + branch).strip() == tip
assert git("show", f"refs/loom/archive/{branch}:exploration.txt") == "keep this committed exploration\n"
assert not git("branch", "--list", branch).strip()
assert not workspace.exists(), f"dropped workspace remains: {workspace}"
absent(git("worktree", "list", "--porcelain"), str(workspace))
assert git("branch", "--show-current").strip() == "main"
