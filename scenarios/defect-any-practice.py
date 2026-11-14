# Scenario: defects come with core, so a game project has them too: pointing at a finalized thread posts a defect; pointing at a thread nobody approved is refused
# Checks: REQ-24 Design "A defect is a core deliverable"; design/project.md "Rules that hold on both sides exist only once"
# Approved: quantuzo
from lib import *

repro = "dash into a bullet → expected a parry flash, saw nothing"
refused(
    ex,
    "new",
    "defect",
    "parry flash missing",
    "--set",
    "violates=THREAD-2",
    "--set",
    "repro=" + repro,
)
ex(
    "new",
    "defect",
    "parry flash missing",
    "--set",
    "violates=THREAD-1",
    "--set",
    "repro=" + repro,
)
contains(ex("show", "FIX-1"), "status: open")
refused(loom, "new", "defect", "no pointer", "--set", "repro=" + repro)
