# Scenario: work-record writes stay local-only on loom add/resolve (no remote push), sync across machines via loom ledger sync and loom enter/order, and clean up the remote ref when the deliverable lands
# Checks: REQ-53 Design 5; Q-1 resolution
from lib import *

fw = framework().resolve()
verify("true")
human = {"LOOM_GATE_BY": "quantuzo"}

# Enable push = true on a bare remote and clone a second machine.
cfg = Path("loom.toml")
cfg.write_text(cfg.read_text().replace("push = false", "push = true"))
git("add", "loom.toml")
git("commit", "-qm", "enable ledger push")

remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("ledger", "init")
loom("new", "requirement", "cross machine work record")
git("push", "-q", "origin", "main")

b = str(GAME) + ".machine_b"
git("clone", "-q", "-b", "main", remote, b)


def B(*args, **kw):
    env = {"XDG_CACHE_HOME": str(GAME) + ".cache_b", **(kw.pop("env", {}) or {})}
    return loom(*args, cwd=b, env=env, **kw)


B("setup")

# Machine A writes work records: local-only (not pushed to remote yet).
loom("add", "REQ-1", "thought", "text=note from machine A", "by=developer")
loom("add", "REQ-1", "left", "text=follow up on machine B")
contains(git("show", "refs/loom/work/REQ-1:REQ-1.md"), "note from machine A")
refused(git, "--git-dir=" + remote, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")

# Machine A runs ledger sync: refs/loom/work/REQ-1 is pushed to remote.
loom("ledger", "sync")
contains(git("--git-dir=" + remote, "show", "refs/loom/work/REQ-1:REQ-1.md"), "note from machine A")

# Machine B runs loom enter REQ-1: automatically fetches refs/loom/work/REQ-1 from remote.
B("enter", "REQ-1")
contains(B("show", "REQ-1", "thoughts", "left"), "note from machine A")
contains(B("show", "REQ-1", "thoughts", "left"), "L-1 follow up on machine B")

# Machine B adds a change and syncs; Machine A fetches it on ledger sync.
B("add", "REQ-1", "change", "text=continued on machine B")
B("ledger", "sync")
loom("ledger", "sync")
contains(loom("show", "REQ-1", "changes"), "continued on machine B")

# Machine A lands REQ-1: remote refs/loom/work/REQ-1 is deleted and main:records/REQ-1.md has both machines' entries.
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = Path(order["workspace"])
e1 = {"LOOM_ORDER": order["token"]}
loom("resolve", "REQ-1#L-1", "done here", env=e1, cwd=one)
loom("write", "REQ-1", "design", input="Works across machines.\n", env=e1, cwd=one)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/sync.py\n", env=e1, cwd=one)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e1, cwd=one)
loom("set", "REQ-1", "traced=yes", env=e1, cwd=one)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env=human, cwd=one)
loom("set", "REQ-1", "status=building", env=e1, cwd=one)
write(one / "sync.txt", "synced\n")
git("add", "sync.txt", cwd=one)
git("commit", "-qm", "[REQ-1] synced", cwd=one)
loom("set", "REQ-1", "status=done", env=e1, cwd=one)

refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")
refused(git, "--git-dir=" + remote, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")
landed = git("show", "main:records/REQ-1.md")
contains(landed, "note from machine A")
contains(landed, "continued on machine B")
contains(landed, "[x] L-1 follow up on machine B → done here")
