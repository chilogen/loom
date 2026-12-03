# Scenario: a version is cut on a commit that landed, without running the scenarios again: a commit made straight on main can't be cut, and the refusal says to land it as a requirement or a defect; a later landing accepts that commit along with its own work, and a version can then be cut on it
# Checks: REQ-28 Design "One acceptance per landing; cutting a version doesn't accept again"
from lib import *

fw = framework().resolve()
runs = Path(str(GAME) + ".acceptance-runs").resolve()
verify(f"echo run >> {runs}")


def accepted():
    return len(runs.read_text().splitlines()) if runs.exists() else 0


def land(title, change):
    id = loom("new", "requirement", title).split()[0]
    wt = Path(json.loads(loom("order", id, "--as", "developer"))["workspace"])
    loom("write", id, "design", input=f"{title}.")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n")
    loom("set", id, "traced=yes")
    loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
         env={"LOOM_GATE_BY": "quantuzo"})
    change(wt)
    git("add", "-A", cwd=wt)
    git("commit", "-qm", title, cwd=wt)
    loom("set", id, "status=done", cwd=wt)
    return id


def bump(where, line):
    p = Path(where) / "loomkit/__init__.py"
    p.write_text(p.read_text() + f"# {line}\n")


# The acceptance command was committed straight on main: no version is cut on it.
out = refused(loom, "upgrade")
contains(out, "requirement")
assert git("tag").split() == ["v0.1.0"]
assert accepted() == 0

# Landing runs the scenarios once; cutting the version on what landed runs them no more.
land("engine says hello", lambda wt: bump(wt, "hello"))
assert accepted() == 1
landed = git("rev-parse", "main")
loom("upgrade")
assert accepted() == 1
assert git("rev-parse", "v0.1.1^{commit}") == landed
contains(loom("version"), "0.1.1")
assert git("branch", "--show-current").strip() == "main"

# Straight on main again: refused, nothing cut, nothing run.
bump(fw, "by hand")
git("commit", "-qam", "by hand on main")
contains(refused(loom, "upgrade"), "requirement")
assert git("tag").split() == ["v0.1.0", "v0.1.1"]
assert accepted() == 1

# The next landing carries the hand commit with it, accepted together; that can be cut.
land("engine says goodbye", lambda wt: bump(wt, "goodbye"))
assert accepted() == 2
contains(git("show", "main:loomkit/__init__.py"), "by hand")
loom("upgrade")
assert accepted() == 2
assert git("rev-parse", "v0.1.2^{commit}") == git("rev-parse", "main")
