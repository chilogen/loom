# Scenario: when a human says "approved" in conversation, an Agent can post it on their behalf; the ledger records it as by proxy, not by hand
# Checks: design/posting.md "Trust first", "Doing and judging each have their own entry"
# Approved: quantuzo
from lib import *

thread_in_review()
token = jget(ex("order", "THREAD-2", "--as", "designer"), "token")
ex(
    "set",
    "THREAD-2",
    "status=production",
    "approved_by=director",
    env={"LOOM_ORDER": token, "LOOM_GATE_BY": "director"},
)
contains(ex("show", "THREAD-2"), "status: production")
contains(ex("history", "THREAD-2"), "by proxy")
absent(ex("history", "THREAD-2"), "by hand")
absent(ex("next", "human"), "THREAD-2")
