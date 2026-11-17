# Scenario: defects come with core, so a game project has them too: pointing at a requirement whose design a human confirmed posts a defect; pointing at a requirement nobody judged is refused
# Checks: REQ-24 Design "A defect is a core deliverable"; design/project.md "Rules that hold on both sides exist only once"
# Approved:
from lib import *

repro = "dash into a bullet → expected a parry flash, saw nothing"
# The example's REQ-2 waits on a human: nobody judged it yet. REQ-1 is done, its design confirmed.
refused(
    ex,
    "new",
    "defect",
    "parry flash missing",
    "--set",
    "violates=REQ-2",
    "--set",
    "repro=" + repro,
)
ex(
    "new",
    "defect",
    "parry flash missing",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=" + repro,
)
contains(ex("show", "FIX-1"), "status: open")
refused(loom, "new", "defect", "no pointer", "--set", "repro=" + repro)
