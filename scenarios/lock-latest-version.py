# Scenario: the framework repository's lock says "use the latest version" once, with no VERSION file; upgrading means cutting an annotated tag on a commit that landed (its scenarios passed when it landed) and whose generated files were assembled by that version, with no extra commit on main; another machine uses it once it gets the tag; rolling back is also cutting a new tag
# Checks: design/two-histories.md "Versions are tags, the lock doesn't write itself"
from lib import *
import re

framework()
def land(title, change):
    """A requirement from wanted to one commit on main, through its own workspace."""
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


def append(path, text):
    def change(wt):
        p = Path(wt) / path
        p.write_text(p.read_text() + text)
    return change

lock = Path("loom.lock").read_text()
assert not re.search("[0-9a-f]{40}", lock)
assert not Path("VERSION").exists()
contains(loom("version"), "0.1.0")
remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
other = str(GAME) + ".second"
git("clone", "-q", remote, other)
verify("true")
land("change engine", append("loomkit/__init__.py", "# a new version\n"))
contains(loom("version"), "0.1.0")
land("changed the source of generated files without assembling",
     append("project/extensions/loom-dev/AGENTS.base.md", "This version has one more sentence of introduction.\n"))
contains(refused(loom, "upgrade"), "generated")
assert len(git("tag").splitlines()) == 1
land("revert", lambda wt: git("checkout", "-q", "HEAD~1", "--", "project/extensions/loom-dev/AGENTS.base.md", cwd=wt))
head = git("rev-parse", "HEAD")
loom("upgrade")
assert git("rev-parse", "HEAD") == head
assert not git("status", "--porcelain").strip()
assert Path("loom.lock").read_text() == lock
assert git("cat-file", "-t", "v0.1.1").strip() == "tag"
assert git("rev-parse", "v0.1.1^{commit}") == head
out = git("cat-file", "-p", "v0.1.1")
assert re.search("^tagger ", out, re.M)
contains(out, "scenario")
contains(loom("version"), "0.1.1")
git("push", "-q", "origin", "--tags")
e = {"XDG_CACHE_HOME": str(GAME) + ".machine2"}
contains(loom("version", cwd=other, env=e), "0.1.0")
git("-C", other, "fetch", "-q", "--tags")
contains(loom("version", cwd=other, env=e), "0.1.1")
loom("upgrade", "--ref", "v0.1.0")
assert git("rev-parse", "v0.1.2^{commit}") == git("rev-parse", "v0.1.0^{commit}")
contains(loom("version"), "0.1.2")
