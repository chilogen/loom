# Scenario: an occupied order exposes one structured view that distinguishes its issuing source, its latest sourced activity, newer unsourced work, and its local work locator without calling any of them a verified current holder
# Checks: REQ-45 "Expose one structured occupancy record, with evidence qualified" and "Keep issuance, sourced activity, and unsourced activity separate"
# Approved: quantuzo, 2026-11-20
from lib import *

import socket


for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI", "GIT_AUTHOR_NAME",
):
    os.environ.pop(key, None)

framework()
loom("new", "requirement", "qualified occupancy")
order = json.loads(loom(
    "order", "REQ-1", "--as", "developer",
    env={"LOOM_HARNESS": "claude", "LOOM_SESSION": "issuing-session",
         "GIT_AUTHOR_NAME": "alice"},
))
workspace = Path(order["workspace"])
record = json.loads(git("show", "refs/loom/ledger:orders/REQ-1.developer.json"))

# The stored record is structured and keeps its token private from public views.
assert record["issued_from"] == {"harness": "claude", "session": "issuing-session"}
assert record["initiated_by"] == {"name": "alice", "source": "ledger-actor"}
assert record["work"]["branch"] == order["branch"]
assert record["work"]["machine"] == socket.gethostname()
assert Path(record["work"]["workspace"]) == workspace

shown = loom("show", "REQ-1")
contains(shown, "Active order occupancy")
contains(shown, "issuing source")
contains(shown, "claude")
contains(shown, "issuing-session")
contains(shown, "alice")
contains(shown, "ledger actor")
contains(shown, socket.gethostname())
contains(shown, str(workspace))
contains(shown, "not a verified current holder")
absent(shown, order["token"])
refusal = refused(loom, "order", "REQ-1", "--as", "developer")
for fact in ("issuing source", "issuing-session", "alice", str(workspace),
             "not a verified current holder"):
    contains(refusal, fact)
absent(refusal, order["token"])

# A token-authenticated write records the source that actually performed it,
# without changing the immutable issuing source.
loom("add", "REQ-1", "said", "text=continued elsewhere",
     env={"LOOM_ORDER": order["token"], "CODEX_THREAD_ID": "working-session"},
     cwd=workspace)
shown = loom("show", "REQ-1")
contains(shown, "issuing-session")
contains(shown, "latest sourced activity")
contains(shown, "codex")
contains(shown, "working-session")

# A write without the order is not attributed to the occupant.
loom("add", "REQ-1", "said", "text=an observer commented",
     env={"LOOM_HARNESS": "custom-observer", "LOOM_SESSION": "observer-session"})
shown = loom("show", "REQ-1")
contains(shown, "working-session")
absent(shown, "observer-session")

# A newer branch commit is real work evidence but carries no harness/session.
write(workspace / "progress.txt", "work in progress\n")
git("add", "progress.txt", cwd=workspace)
git("commit", "-qm", "progress without harness provenance", cwd=workspace)
shown = loom("show", "REQ-1")
contains(shown, "latest activity: branch commit")
contains(shown, "source unavailable")
contains(shown, "latest sourced activity")
contains(shown, "working-session")

