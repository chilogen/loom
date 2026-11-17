# Scenario: humans decide what goes first: an Agent can't fill priority; once a human sets it, ./loom next sorts by it and unset ones come after
# Checks: design/project.md "Rules that hold on both sides exist only once" (priority is set by humans)
# Approved:
from lib import *
import re

for title in ("dash", "parry", "mirror-wall"):
    loom("new", "requirement", title)


def order():
    return re.findall(r"REQ-[0-9]+", loom("next", "dev"))


def files():
    return sorted(p.name for p in Path(".ledger/requirements").glob("*.md"))


assert order() == ["REQ-1", "REQ-2", "REQ-3"]
assert files() == [
    "4-REQ-1-dash.md",
    "4-REQ-2-parry.md",
    "4-REQ-3-mirror-wall.md",
]
contains(refused(loom, "set", "REQ-3", "priority=high"), "LOOM_GATE_BY")
refused(loom, "new", "requirement", "double jump", "--set", "priority=high")
refused(loom, "set", "REQ-1", "priority=urgent")
loom("set", "REQ-3", "priority=high", env={"LOOM_GATE_BY": "amy"})
loom("set", "REQ-1", "priority=low", env={"LOOM_GATE_BY": "amy"})
assert order() == ["REQ-3", "REQ-1", "REQ-2"]
assert files() == [
    "1-REQ-3-mirror-wall.md",
    "3-REQ-1-dash.md",
    "4-REQ-2-parry.md",
]
contains(loom("history", "REQ-3"), "amy")
