# Scenario: before staleness only the known initiating user can authorize takeover, and a successful early takeover atomically replaces the token and audits the displaced occupancy
# Checks: REQ-45 "Keep cooperative handover, stale takeover, and early forced takeover distinct" and "Replace atomically and preserve the displaced evidence"
# Approved: quantuzo, 2026-11-20
from lib import *


framework()
loom("new", "requirement", "user-authorized takeover")
order = json.loads(loom(
    "order", "REQ-1", "--as", "developer",
    env={"GIT_AUTHOR_NAME": "alice", "LOOM_HARNESS": "claude",
         "LOOM_SESSION": "occupied-session"},
))
workspace = Path(order["workspace"])
record_path = "orders/REQ-1.developer.json"
before = git("show", "refs/loom/ledger:" + record_path)

# An Agent's belief and a different human's judgment are both insufficient.
contains(refused(
    loom, "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "24"},
), "alice must authorize early takeover")
contains(refused(
    loom, "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "24", "LOOM_GATE_BY": "bob"},
), "alice must authorize early takeover")
assert git("show", "refs/loom/ledger:" + record_path) == before
loom("add", "REQ-1", "said", "text=old token still works",
     env={"LOOM_ORDER": order["token"]}, cwd=workspace)

# Alice explicitly authorizes by proxy. The replacement describes the transfer,
# reuses the workspace, and invalidates the old token immediately.
replacement = json.loads(loom(
    "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "24", "LOOM_GATE_BY": "alice",
         "CODEX_THREAD_ID": "replacement-session", "GIT_AUTHOR_NAME": "alice"},
))
assert replacement["token"] != order["token"]
assert Path(replacement["workspace"]) == workspace
assert replacement["takeover"]["kind"] == "early forced takeover"
assert replacement["takeover"]["authorized_by"] == "alice"
assert replacement["takeover"]["source"] == "by-proxy"
assert replacement["takeover"]["displaced"]["issued_from"] == {
    "harness": "claude", "session": "occupied-session",
}
contains(refused(loom, "add", "REQ-1", "said", "text=old token is void",
                 env={"LOOM_ORDER": order["token"]}, cwd=workspace), "taken over")
loom("add", "REQ-1", "said", "text=replacement continues",
     env={"LOOM_ORDER": replacement["token"]}, cwd=workspace)
history = loom("history", "REQ-1")
contains(history, "early forced takeover")
contains(history, "authorized by alice")
contains(history, "by proxy")
contains(history, "occupied-session")

# A by-hand judgment is distinguished in the same operation.
loom("new", "requirement", "takeover confirmed on the page")
second = json.loads(loom("order", "REQ-2", "--as", "developer",
                         env={"GIT_AUTHOR_NAME": "carol"}))
hand = json.loads(loom(
    "order", "REQ-2", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "24", "LOOM_BY_HAND": "carol"},
))
assert hand["takeover"]["authorized_by"] == "carol"
assert hand["takeover"]["source"] == "by-hand"
contains(refused(loom, "add", "REQ-2", "said", "text=old token is void",
                 env={"LOOM_ORDER": second["token"]}), "taken over")

