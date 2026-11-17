# Scenario: checkpoint finds the current harness and conversation without mixing equal identifiers from another harness, and preserves explicit-session and no-session fallbacks without writing
# Checks: REQ-11 "Make sources readable without adding a conversation service"
# Approved:
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

ex("add", "REQ-3", "said", "text=from Claude",
   env={"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "same-identifier"})
ex("add", "REQ-2", "said", "text=from Codex",
   env={"CODEX_THREAD_ID": "same-identifier"})
before = git("-C", EXAMPLE, "rev-parse", "refs/loom/ledger")
codex = ex("checkpoint", env={"CODEX_THREAD_ID": "same-identifier"})
contains(codex, "REQ-2")
absent(codex, "REQ-3")
claude = ex("checkpoint", env={"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "same-identifier"})
contains(claude, "REQ-3")
absent(claude, "REQ-2")
fresh = ex("checkpoint", env={"CODEX_THREAD_ID": "another-conversation"})
absent(fresh, "REQ-3")
absent(fresh, "REQ-2")

# A session-only explicit call retains the previous identifier-only lookup.
legacy = ex("checkpoint", env={"LOOM_SESSION": "same-identifier"})
contains(legacy, "REQ-3")
contains(legacy, "REQ-2")
fallback = ex("checkpoint")
contains(fallback, "REQ-3")
contains(fallback, "REQ-2")
assert git("-C", EXAMPLE, "rev-parse", "refs/loom/ledger") == before
