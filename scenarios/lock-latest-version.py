# Scenario: the framework repository's lock says "use the latest version" once, with no VERSION file; upgrading means cutting an annotated tag on a commit where all scenarios pass and generated files were assembled by that version, with no extra commit on main; another machine uses it once it gets the tag; rolling back is also cutting a new tag
# Checks: design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
from lib import *
import re

framework()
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
with open("loomkit/__init__.py", "a") as f:
    f.write("# a new version\n")
git("commit", "-q", "-am", "change engine")
contains(loom("version"), "0.1.0")
verify("false")
contains(refused(loom, "upgrade"), "scenario")
assert len(git("tag").splitlines()) == 1
verify("true")
with open("project/extensions/loom-dev/AGENTS.base.md", "a") as f:
    f.write("This version has one more sentence of introduction.\n")
git("commit", "-q", "-am", "changed the source of generated files without assembling")
contains(refused(loom, "upgrade"), "generated")
assert len(git("tag").splitlines()) == 1
git("checkout", "-q", "HEAD~1", "--", "project/extensions/loom-dev/AGENTS.base.md")
git("commit", "-q", "-am", "revert")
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
