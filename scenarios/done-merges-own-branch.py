# Scenario: done is run from the requirement's own branch: from another requirement's branch it is refused with "./loom enter" and nothing lands; from its own branch it lands only that branch and leaves the others alone; a requirement that no longer lands cleanly is refused with "./loom enter", not a git command
# Checks: REQ-27 Design "`done` is run from the requirement's own branch"
from lib import *

fw = framework().resolve()
one, two = (Path(str(fw) + "_worktree") / id for id in ("REQ-1", "REQ-2"))
verify("true")


def ready(id, title):
    loom("new", "requirement", title)
    loom("write", id, "design", input="a design")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n")
    loom("set", id, "traced=yes")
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
write(one / "one.txt", "one\n")
git("add", "one.txt", cwd=one)
git("commit", "-qm", "page work", cwd=one)
loom("enter", "REQ-2")
assert not (two / "one.txt").exists()
write(two / "two.txt", "two\n")
git("add", "two.txt", cwd=two)
git("commit", "-qm", "lock work", cwd=two)
contains(refused(loom, "set", "REQ-1", "status=done", cwd=two), "loom enter REQ-1")
assert not git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")
contains(loom("show", "REQ-1"), "status: building")
loom("enter", "REQ-1")
loom("set", "REQ-1", "status=done", cwd=one)
assert git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")
git("cat-file", "-e", "main:one.txt")
refused(git, "cat-file", "-e", "main:two.txt")
refused(git, "rev-parse", "-q", "--verify", "refs/heads/REQ-1-readable-page")
git("rev-parse", "-q", "--verify", "refs/heads/REQ-2-lock-by-tag")
assert git("branch", "--show-current").strip() == "main"
write("two.txt", "main's two\n")
git("add", "two.txt")
git("commit", "-qm", "two on main")
out = refused(loom, "set", "REQ-2", "status=done", cwd=two)
contains(out, "loom enter REQ-2")
absent(out, "git merge")
contains(loom("show", "REQ-2"), "status: building")
