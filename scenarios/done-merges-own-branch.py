# Scenario: done is run from the requirement's own branch: from another requirement's branch it is refused with "./loom enter" and nothing lands; from its own branch it lands only that branch and leaves the others alone; a requirement that no longer lands cleanly is refused with "./loom enter", not a git command
# Checks: REQ-27 Design "`done` is run from the requirement's own branch"
# Approved: quantuzo
from lib import *

framework()
verify("true")


def ready(id, title):
    loom("new", "requirement", title)
    loom("write", id, "design", input="a design")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom(
        "set",
        id,
        "design_by=quantuzo",
        "scenarios_by=quantuzo",
        "status=building",
        env={"LOOM_GATE_BY": "quantuzo"},
    )


ready("REQ-1", "readable page")
ready("REQ-2", "lock by tag")
loom("enter", "REQ-1")
write("one.txt", "one\n")
git("add", "one.txt")
git("commit", "-qm", "page work")
loom("enter", "REQ-2")
assert not Path("one.txt").exists()
write("two.txt", "two\n")
git("add", "two.txt")
git("commit", "-qm", "lock work")
contains(refused(loom, "set", "REQ-1", "status=done"), "loom enter REQ-1")
assert not git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")
contains(loom("show", "REQ-1"), "status: building")
loom("enter", "REQ-1")
loom("set", "REQ-1", "status=done")
assert git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")
git("cat-file", "-e", "main:one.txt")
refused(git, "cat-file", "-e", "main:two.txt")
refused(git, "rev-parse", "-q", "--verify", "refs/heads/REQ-1-readable-page")
git("rev-parse", "-q", "--verify", "refs/heads/REQ-2-lock-by-tag")
git("switch", "-q", "main")
write("two.txt", "main's two\n")
git("add", "two.txt")
git("commit", "-qm", "two on main")
git("switch", "-q", "REQ-2-lock-by-tag")
out = refused(loom, "set", "REQ-2", "status=done")
contains(out, "loom enter REQ-2")
absent(out, "git merge")
contains(loom("show", "REQ-2"), "status: building")
