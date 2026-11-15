# Scenario: history shows each posting's available conversation and never folds different sources together; shared session identifiers remain unchanged without synthetic participant identities
# Checks: REQ-11 "Record postings, not every participant behind them" and "Make sources readable without adding a conversation service"
# Approved: quantuzo
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

framework()
loom("new", "requirement", "several conversations contribute")
before = git("rev-parse", "refs/loom/ledger").strip()
for harness, session in (
    ("claude", "first-conversation"),
    ("claude", "second-conversation"),
    ("codex", "second-conversation"),
    ("codex", "shared-conversation"),
    ("codex", "shared-conversation"),
):
    loom("add", "REQ-1", "said", "text=a contribution",
         env={"LOOM_HARNESS": harness, "LOOM_SESSION": session})
loom("add", "REQ-1", "said", "text=a contribution")
history = loom("history", "REQ-1")
rows = [line for line in history.splitlines() if "add said" in line]
assert len(rows) in (5, 6), history  # Same-source entries may still fold.
assert sum("first-conversation" in row and "claude" in row for row in rows) == 1, history
assert sum("second-conversation" in row and "claude" in row for row in rows) == 1, history
assert sum("second-conversation" in row and "codex" in row for row in rows) == 1, history
assert any("shared-conversation" in row and "codex" in row for row in rows), history
assert any("unknown" in row for row in rows), history
messages = git("log", before + "..refs/loom/ledger", "--format=%B")
assert messages.count("Loom-Session: shared-conversation\n") == 2, messages
absent(messages, "Loom-Agent:")
absent(messages, "Loom-Parent")
absent(messages, "Loom-Subagent")
absent(messages, "Loom-Session: unknown")
