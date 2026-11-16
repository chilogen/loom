# Scenario: in a repository that doesn't push its ledger (push = false) but whose remote has one, a fresh clone gets that ledger on ./loom setup instead of an empty one: it sees the remote's deliverables and check is clean; its own writes still stay off the remote; and ledger sync doesn't say it synced when pushing is off
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"; "The ledger commit a pointer points to must be fetchable by everyone"
from lib import *

framework()
contains(Path("loom.toml").read_text(), "push = false")
loom("new", "requirement", "readable page")
remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
git("push", "-q", "origin", "refs/loom/ledger:refs/loom/ledger")
published = git("--git-dir=" + remote, "rev-parse", "refs/loom/ledger")
b = str(GAME) + ".second"
git("clone", "-q", "-b", "main", remote, b)


def B(*args, **kw):
    return loom(*args, cwd=b, env={"XDG_CACHE_HOME": str(GAME) + ".machine2"}, **kw)


B("setup")
assert git("rev-parse", "refs/loom/ledger", cwd=b) == published
contains(B("show", "REQ-1"), "status: wanted")
contains(B("next"), "REQ-1")
B("check")
B("new", "requirement", "opens offline")
assert git("--git-dir=" + remote, "rev-parse", "refs/loom/ledger") == published
out = B("ledger", "sync", combined=True)
absent(out, "Ledger synced")
contains(out, "push = false")
assert git("--git-dir=" + remote, "rev-parse", "refs/loom/ledger") == published
