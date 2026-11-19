# Scenario: occupancy metadata survives replay, while historical orders with none of it remain usable and honestly unavailable; only their early-takeover path is withheld
# Checks: REQ-45 "Snapshot the initiating user without guessing" and "Compatibility and scope"
# Approved: quantuzo, 2026-11-20
from lib import *


framework()
config = Path("loom.toml")
write(config, config.read_text().replace("push = false", "push = true"))
git("commit", "-q", "-am", "enable synchronization")
loom("new", "requirement", "compatible occupancy")
remote = str(GAME) + ".occupancy-remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("ledger", "sync")

# Take the order while the ledger remote is unavailable. Synchronization later
# really replays that recorded command on the remote ledger's latest state.
git("remote", "set-url", "origin", str(GAME) + ".unavailable")
order = json.loads(loom(
    "order", "REQ-1", "--as", "developer",
    env={"GIT_AUTHOR_NAME": "alice", "LOOM_HARNESS": "claude",
         "LOOM_SESSION": "original-session"},
))
record_path = "orders/REQ-1.developer.json"
initial = json.loads(git("show", "refs/loom/ledger:" + record_path))

# Replay keeps the original order/occupancy provenance rather than assigning
# the synchronizer's source.
git("remote", "set-url", "origin", remote)
loom("ledger", "sync", env={"CODEX_THREAD_ID": "synchronizer-session",
                            "GIT_AUTHOR_NAME": "sync-user"})
replayed = json.loads(git("show", "refs/loom/ledger:" + record_path))
assert replayed["token"] == order["token"]
assert replayed["issued_from"] == initial["issued_from"]
assert replayed["initiated_by"] == initial["initiated_by"]
assert replayed["work"] == initial["work"]
absent(json.dumps(replayed), "synchronizer-session")
absent(json.dumps(replayed), "sync-user")

# Install a minimal pre-REQ-45 order record in this disposable ledger.
legacy = {key: initial[key] for key in ("id", "as", "token", "issued", "issued_from")}
parent = git("rev-parse", "refs/loom/ledger").strip()
index_env = {"GIT_INDEX_FILE": str(GAME) + ".legacy-occupancy.index"}
git("read-tree", parent, env=index_env)
blob = git("hash-object", "-w", "--stdin", input=json.dumps(legacy)).strip()
git("update-index", "--add", "--cacheinfo", "100644," + blob + "," + record_path,
    env=index_env)
tree = git("write-tree", env=index_env).strip()
commit = git("commit-tree", tree, "-p", parent, "-m", "historical occupancy fixture").strip()
git("update-ref", "refs/loom/ledger", commit, parent)

shown = loom("show", "REQ-1")
contains(shown, "initiating user: unavailable")
contains(shown, "work location: unavailable")
contains(shown, "issuing source")
contains(shown, "original-session")
absent(shown, order["token"])
loom("add", "REQ-1", "said", "text=historical token still works",
     env={"LOOM_ORDER": order["token"]})

# Even a claimed human identity cannot match an initiating user that was never
# recorded. Ordinary stale takeover remains available.
contains(refused(
    loom, "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "24", "LOOM_GATE_BY": "alice"},
), "initiating user is unavailable")
replacement = json.loads(loom(
    "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "0"},
))
assert replacement["token"] != order["token"]
assert replacement["takeover"]["kind"] == "stale takeover"

