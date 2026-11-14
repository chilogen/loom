# Scenario: whoever finds that the code doesn't do what a human already judged posts a defect in one command, even while holding an order for something else; the defect waits, unclaimed, in the to-dos, nobody stops for a human, and the order at hand is untouched
# Checks: REQ-24 Design "A defect is a core deliverable; each practice adds how it's accepted"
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
loom("new", "requirement", "something else")
token = jget(loom("order", "REQ-2", "--as", "developer"), "token")
loom(
    "new",
    "defect",
    "a judgment card sends you to another file",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=./loom next human --json → the basis says 'see design/x.md'; expected the text itself",
    env={"LOOM_ORDER": token},
)
out = loom("show", "FIX-1")
contains(out, "status: open")
import re

assert not re.search(r"^owner: *[^ \n]", out, re.M)
contains(loom("show", "REQ-2"), "owner: developer")
loom("write", "REQ-2", "want", input="Still on it.", env={"LOOM_ORDER": token})
contains(loom("next"), "FIX-1")
absent(loom("next", "human"), "FIX-1")
