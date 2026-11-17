# Scenario: when a requirement is dropped, its branch leaves the everyday view (git branch, git tag) but its work is kept under refs/loom/archive/
# Checks: REQ-27 Design "A dropped requirement's branch is kept out of sight"
# Approved: quantuzo
from lib import *

fw = framework().resolve()
loom("new", "requirement", "readable page")
loom("enter", "REQ-1")
os.chdir(Path(str(fw) + "_worktree") / "REQ-1")
write("x.txt", "x\n")
git("add", "x.txt")
git("commit", "-qm", "explored")
tip = git("rev-parse", "HEAD")
git("switch", "-q", "--detach")
os.chdir(fw)
loom("set", "REQ-1", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
assert not git("branch", "--list", "REQ-1-*").strip()
absent(git("tag"), "REQ-1")
assert (
    git("rev-parse", "-q", "--verify", "refs/loom/archive/REQ-1-readable-page") == tip
)
contains(git("log", "--format=%s", "refs/loom/archive/REQ-1-readable-page"), "explored")
