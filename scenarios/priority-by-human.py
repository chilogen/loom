# Scenario: humans decide what goes first: an Agent can't fill priority; once a human sets it, ./loom next sorts by it and unset ones come after
# Checks: design/project.md "Rules that hold on both sides exist only once" (priority is set by humans)
# Approved: quantuzo
from lib import *
import re

for title in ("dash", "parry", "mirror-wall"):
    loom("new", "thread", title)


def order():
    return re.findall(r"THREAD-[0-9]+", loom("next", "ideation"))


def files():
    return sorted(p.name for p in Path(".ledger/pipeline/threads").glob("*.md"))


assert order() == ["THREAD-1", "THREAD-2", "THREAD-3"]
assert files() == [
    "4-THREAD-1-dash.md",
    "4-THREAD-2-parry.md",
    "4-THREAD-3-mirror-wall.md",
]
contains(refused(loom, "set", "THREAD-3", "priority=high"), "LOOM_GATE_BY")
refused(loom, "new", "thread", "double jump", "--set", "priority=high")
refused(loom, "set", "THREAD-1", "priority=urgent")
loom("set", "THREAD-3", "priority=high", env={"LOOM_GATE_BY": "amy"})
loom("set", "THREAD-1", "priority=low", env={"LOOM_GATE_BY": "amy"})
assert order() == ["THREAD-3", "THREAD-1", "THREAD-2"]
assert files() == [
    "1-THREAD-3-mirror-wall.md",
    "3-THREAD-1-dash.md",
    "4-THREAD-2-parry.md",
]
contains(loom("history", "THREAD-3"), "amy")
