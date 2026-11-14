# Scenario: a defect must point at something a human has judged and say how to reproduce it; a defect with no pointer, a pointer to nothing, to something nobody judged, or to a judgment that went stale is refused, nothing is posted, and the refusal says it isn't a defect
# Checks: REQ-24 Design "The pointer is a deliverable a human has judged"; "Engine: two generic points" (creating is entering the first status)
# Approved: quantuzo
from lib import *

framework()


def design(id, text):
    loom("write", id, "design", input=text)


loom("new", "requirement", "judged")
design("REQ-1", "Cards are self-contained.")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom("new", "requirement", "not judged")
design("REQ-2", "The page opens offline.")
loom("new", "requirement", "judged, then changed")
design("REQ-3", "Cards sort by priority.")
loom("set", "REQ-3", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
design("REQ-3", "Cards sort by priority, then by age.")
repro = "repro=./loom next human → expected X, saw Y"


def rejection(*args):
    out = refused(loom, "new", "defect", "cards", *args)
    refused(loom, "show", "FIX-1")
    return out


contains(rejection("--set", repro), "violates")
contains(rejection("--set", "violates=REQ-1"), "repro")
rejection("--set", "violates=REQ-9", "--set", repro)
contains(rejection("--set", "violates=REQ-2", "--set", repro).lower(), "isn't a defect")
rejection("--set", "violates=REQ-3", "--set", repro)
loom(
    "new",
    "defect",
    "cards",
    "--set",
    "violates=REQ-1",
    "--set",
    "at=design/project.md#Principles",
    "--set",
    repro,
)
contains(loom("show", "FIX-1"), "violates: REQ-1")
