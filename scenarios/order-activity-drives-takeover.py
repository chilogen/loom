# Scenario: the occupancy view and stale-takeover guard use the same latest observable activity, while refused attempts leave the order and workspace untouched
# Checks: REQ-45 "Keep issuance, sourced activity, and unsourced activity separate"
# Approved: quantuzo, 2026-11-20
from lib import *


framework()
loom("new", "requirement", "one activity clock")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
write(workspace / "recent.txt", "recent work\n")
git("add", "recent.txt", cwd=workspace)
git("commit", "-qm", "recent work", cwd=workspace)
before_head = git("rev-parse", "HEAD", cwd=workspace).strip()
before_order = git("show", "refs/loom/ledger:orders/REQ-1.developer.json")

shown = loom("show", "REQ-1")
contains(shown, "latest activity: branch commit")
contains(shown, "idle: 0 min")
refusal = refused(
    loom, "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "1"},
)
contains(refusal, "latest activity: branch commit")
contains(refusal, "idle: 0 min")
contains(refusal, "can't take over")

# Refusal neither prepares nor rewrites anything.
assert git("rev-parse", "HEAD", cwd=workspace).strip() == before_head
assert git("show", "refs/loom/ledger:orders/REQ-1.developer.json") == before_order

# The established zero-hour fixture override uses that same evidence and allows
# the normal stale path without a human authorization.
replacement = json.loads(loom(
    "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "0"},
))
assert replacement["token"] != order["token"]
assert Path(replacement["workspace"]) == workspace
assert replacement["takeover"]["kind"] == "stale takeover"
assert "authorized_by" not in replacement["takeover"]
contains(refused(loom, "add", "REQ-1", "said", "text=late",
                 env={"LOOM_ORDER": order["token"]}, cwd=workspace), "taken over")

