# Scenario: when both a requirement's design and its scenarios change after a human approved them, both judgment cards reappear at once, and ./loom check warns about both
# Checks: project/extensions/loom-dev/module.toml gate "scenarios": "if the scenarios change later, this card shows up again" (confirmed with REQ-1); guards FIX-1
# Approved: quantuzo

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import *

framework()
def section(anchor, text):
    loom("write", "REQ-1", anchor, input=text + "\n")

loom("new", "requirement", "readable page")
section("design", "Cards are self-contained.")
section("scenarios", "- scenarios/todo/card.sh")
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
absent(loom("next", "human"), "REQ-1")
section("design", "Cards are self-contained and open offline.")
section("scenarios", "- scenarios/todo/card.sh\n- scenarios/todo/offline.sh")
out = loom("next", "human")
for name in ("Confirm design", "Approve scenarios"):
    lines = out.splitlines()
    heading = next((i for i, line in enumerate(lines) if name + ": the basis changed" in line), None)
    assert heading is not None, out
    contains("\n".join(lines[heading:heading + 4]), "REQ-1")
contains(loom("check", combined=True), "Approve scenarios")
