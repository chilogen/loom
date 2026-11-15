# Scenario: orders retain their initial source across later conversations, legacy orders remain usable, and takeover replaces the token and source without erasing history
# Checks: REQ-11 "Keep the order's initial source and each later write separate"
# Approved: quantuzo
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

framework()
loom("new", "requirement", "one requirement across conversations")
order = json.loads(loom("order", "REQ-1", "--as", "developer",
                        env={"LOOM_HARNESS": "claude", "LOOM_SESSION": "issued-here"}))
assert order.get("issued_from", {}).get("harness") == "claude", order
assert order["issued_from"].get("session") == "issued-here", order
record = "orders/REQ-1.developer.json"
initial = json.loads(git("show", "refs/loom/ledger:" + record))
assert initial["issued_from"] == order["issued_from"]
issued_commit = git("rev-parse", "refs/loom/ledger").strip()

loom("add", "REQ-1", "said", "text=continued from another conversation",
     env={"LOOM_ORDER": order["token"], "CODEX_THREAD_ID": "continued-here"})
message = git("log", "-1", "--format=%B", "refs/loom/ledger")
contains(message, "Loom-Harness: codex")
contains(message, "Loom-Session: continued-here")
absent(message, "Loom-Session: issued-here")
assert json.loads(git("show", "refs/loom/ledger:" + record))["issued_from"] == initial["issued_from"]

# Prepare a historical-format initial fixture in this disposable repository:
# the existing order has only its pre-REQ-11 fields. Verify public posting,
# not the implementation that reads those fields.
legacy = {key: initial[key] for key in ("id", "as", "token", "issued")}
parent = git("rev-parse", "refs/loom/ledger").strip()
index_env = {"GIT_INDEX_FILE": str(GAME) + ".legacy-order.index"}
git("read-tree", parent, env=index_env)
blob = git("hash-object", "-w", "--stdin", input=json.dumps(legacy)).strip()
git("update-index", "--add", "--cacheinfo", "100644," + blob + "," + record, env=index_env)
tree = git("write-tree", env=index_env).strip()
commit = git("commit-tree", tree, "-p", parent, "-m", "historical order fixture").strip()
git("update-ref", "refs/loom/ledger", commit, parent)
loom("add", "REQ-1", "said", "text=old order remains usable",
     env={"LOOM_ORDER": order["token"], "LOOM_HARNESS": "claude", "LOOM_SESSION": "legacy-use"})
contains(loom("show", "REQ-1"), "old order remains usable")
contains(git("log", "-1", "--format=%B", "refs/loom/ledger"), "Loom-Session: legacy-use")

# The established fixture override makes the existing claim eligible for takeover.
replacement = json.loads(loom(
    "order", "REQ-1", "--as", "developer", "--takeover",
    env={"LOOM_STALE_AFTER_HOURS": "0", "LOOM_HARNESS": "codex",
         "LOOM_SESSION": "replacement-conversation"},
))
assert replacement["token"] != order["token"]
assert replacement["issued_from"] == {"harness": "codex", "session": "replacement-conversation"}
assert json.loads(git("show", "refs/loom/ledger:" + record))["issued_from"] == replacement["issued_from"]
contains(refused(loom, "add", "REQ-1", "said", "text=old token cannot post",
                 env={"LOOM_ORDER": order["token"]}), "taken over")
loom("add", "REQ-1", "said", "text=replacement token can post",
     env={"LOOM_ORDER": replacement["token"], "LOOM_HARNESS": "codex",
          "LOOM_SESSION": "replacement-conversation"})
contains(loom("show", "REQ-1"), "replacement token can post")
assert json.loads(git("show", issued_commit + ":" + record))["issued_from"] == initial["issued_from"]
