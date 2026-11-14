# Scenario: two machines each write the ledger several times offline, once racing for the same claim; after sync the remote is still a straight line, the different requirements done on each side are all there with authors and times unchanged, and the losing claim is not posted and the person is told
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
from lib import *

framework()
p = Path("loom.toml")
write(p, p.read_text().replace("push = false", "push = true"))
git("commit", "-q", "-am", "push the ledger to the remote")
for title in ("readable-page", "opens-offline", "the-contested-one"):
    loom("new", "requirement", title)
remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("ledger", "sync")
b = str(GAME) + ".second"
git("clone", "-q", remote, b)


def B(*args, **kw):
    return loom(*args, cwd=b, env={"XDG_CACHE_HOME": str(GAME) + ".machine2"}, **kw)


B("setup")
base = git("--git-dir=" + remote, "rev-parse", "refs/loom/ledger").strip()
git("remote", "set-url", "origin", str(GAME) + ".nowhere")
git("-C", b, "remote", "set-url", "origin", str(GAME) + ".nowhere")
loom("claim", "REQ-1", "--as", "alice")
loom("add", "REQ-1", "said", "text=recorded by A while offline", "by=quantuzo")
loom("claim", "REQ-3", "--as", "alice")
B("claim", "REQ-2", "--as", "bob")
when = git(
    "-C", b, "log", "-1", "--format=%ad", "--date=iso-strict", "refs/loom/ledger"
).strip()
B("claim", "REQ-3", "--as", "bob")
contains(git("log", "-1", "--format=%B", "refs/loom/ledger"), "Loom-Command: ")
git("remote", "set-url", "origin", remote)
git("-C", b, "remote", "set-url", "origin", remote)
loom("ledger", "sync")
contains(B("ledger", "sync", combined=True), "REQ-3")
assert not git(
    "--git-dir=" + remote, "log", "--merges", "--format=%h", "refs/loom/ledger"
).strip()
assert git(
    "--git-dir=" + remote,
    "rev-list",
    "--first-parent",
    "--count",
    base + "..refs/loom/ledger",
) == git("--git-dir=" + remote, "rev-list", "--count", base + "..refs/loom/ledger")
contains(B("show", "REQ-1"), "alice")
contains(B("show", "REQ-2"), "bob")
contains(B("show", "REQ-1"), "recorded by A while offline")
out = B("show", "REQ-3")
contains(out, "alice")
absent(out, "owner: bob")
assert (
    when
    in git(
        "--git-dir=" + remote,
        "log",
        "--format=%ad",
        "--date=iso-strict",
        "--grep=REQ-2",
        "refs/loom/ledger",
    ).splitlines()
)
