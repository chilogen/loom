# Scenario: the ledger isn't a branch: it's not in the branch list, has no checked-out worktree, and is written only by ./loom; when two machines claim the same requirement at once, the later one re-runs on the latest ledger and the claim fails; the ledger's history is a straight line
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
from lib import *

framework()
loom("new", "requirement", "readable page")
git("show-ref", "--verify", "-q", "refs/loom/ledger")
assert (
    git("for-each-ref", "--format=%(refname)", "refs/heads").strip()
    == "refs/heads/main"
)
assert len(git("worktree", "list").splitlines()) == 1
assert not Path(".ledger/.git").exists()
remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
p = Path("loom.toml")
write(p, p.read_text().replace("push = false", "push = true"))
git("commit", "-q", "-am", "push the ledger to the remote")
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("ledger", "sync")
git("--git-dir=" + remote, "show-ref", "--verify", "-q", "refs/loom/ledger")
a = Path.cwd()
b = str(GAME) + ".second"
git("clone", "-q", remote, b)


def B(*args, expected=0):
    return loom(
        *args, cwd=b, env={"XDG_CACHE_HOME": str(GAME) + ".machine2"}, expected=expected
    )


B("setup")
contains(B("show", "REQ-1"), "status: wanted")
loom("claim", "REQ-1", "--as", "alice")
refused(B, "claim", "REQ-1", "--as", "bob")
contains(B("show", "REQ-1"), "alice")
assert not git(
    "--git-dir=" + remote, "log", "--merges", "--format=%h", "refs/loom/ledger"
).strip()
absent(
    git("--git-dir=" + remote, "log", "--format=%s", "refs/loom/ledger"), "manual edit"
)
