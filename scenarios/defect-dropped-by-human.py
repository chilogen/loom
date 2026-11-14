# Scenario: turning down a defect is a human's judgment: an Agent can't drop one; when what was judged turns out unclear, a requirement is derived from the defect and a human drops it, and the timeline says who
# Checks: REQ-24 Design "Core's entry conditions" (dropped requires decided_by, filled only by a human)
# Approved: quantuzo
from lib import *

framework()
loom("new", "requirement", "readable page")
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card on the page is self-contained.",
)
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom(
    "new",
    "defect",
    "a card shows a diff",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=./loom open → a card shows a diff, not text",
)
refused(loom, "set", "FIX-1", "status=dropped")
contains(
    refused(loom, "set", "FIX-1", "status=dropped", "decided_by=developer"),
    "LOOM_GATE_BY",
)
contains(loom("show", "FIX-1"), "status: open")
loom(
    "new", "requirement", "what counts as self-contained for a diff", "--from", "FIX-1"
)
contains(loom("show", "REQ-2"), "FIX-1")
loom(
    "set",
    "FIX-1",
    "status=dropped",
    "decided_by=quantuzo",
    env={"LOOM_GATE_BY": "quantuzo"},
)
contains(loom("history", "FIX-1"), "quantuzo")
absent(loom("next"), "FIX-1")
