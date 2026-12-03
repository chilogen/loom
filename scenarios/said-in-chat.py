# Scenario: when a human says "approved" in conversation, an Agent can post it on their behalf; the ledger records it as by proxy, not by hand
# Checks: design/posting.md "Trust first", "Doing and judging each have their own entry"
from lib import *

token = jget(ex("order", "REQ-2", "--as", "developer"), "token")
ex("write", "REQ-2", "trace", input="Greenfield: touches no existing files.\n", env={"LOOM_ORDER": token})
ex("set", "REQ-2", "traced=yes", env={"LOOM_ORDER": token})
ex(
    "set",
    "REQ-2",
    "design_by=director",
    "scenarios_by=director",
    "status=building",
    env={"LOOM_ORDER": token, "LOOM_GATE_BY": "director"},
)
contains(ex("show", "REQ-2"), "status: building")
contains(ex("history", "REQ-2"), "by proxy")
absent(ex("history", "REQ-2"), "by hand")
absent(ex("next", "human"), "REQ-2")
