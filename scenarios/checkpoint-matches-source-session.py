# Scenario: checkpoint finds the current harness and conversation without mixing equal identifiers from another harness, and preserves explicit-session and no-session fallbacks without writing
# Checks: REQ-11 "Make sources readable without adding a conversation service"
# Approved: quantuzo
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

ex("add", "THREAD-1", "fr", "text=from Claude",
   env={"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "same-identifier"})
ex("add", "THREAD-2", "fr", "text=from Codex",
   env={"CODEX_THREAD_ID": "same-identifier"})
before = git("-C", EXAMPLE, "rev-parse", "refs/loom/ledger")
codex = ex("checkpoint", env={"CODEX_THREAD_ID": "same-identifier"})
contains(codex, "THREAD-2")
absent(codex, "THREAD-1")
claude = ex("checkpoint", env={"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "same-identifier"})
contains(claude, "THREAD-1")
absent(claude, "THREAD-2")
fresh = ex("checkpoint", env={"CODEX_THREAD_ID": "another-conversation"})
absent(fresh, "THREAD-1")
absent(fresh, "THREAD-2")

# A session-only explicit call retains the previous identifier-only lookup.
legacy = ex("checkpoint", env={"LOOM_SESSION": "same-identifier"})
contains(legacy, "THREAD-1")
contains(legacy, "THREAD-2")
fallback = ex("checkpoint")
contains(fallback, "THREAD-1")
contains(fallback, "THREAD-2")
assert git("-C", EXAMPLE, "rev-parse", "refs/loom/ledger") == before
