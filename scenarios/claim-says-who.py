# Scenario: claiming a requirement only records who is on it, whether it's wanted or already building: the status doesn't change, someone else can't claim it while the claimant is active, and a takeover after the claimant goes quiet changes only the owner; once claimed, it leaves the "Wanted, nobody on it" to-do list
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — starting is claiming, and claiming no longer moves status
from lib import *

framework()
loom("new", "requirement", "readable page")


def nobody():
    out = []
    active = False
    for line in loom("next").splitlines():
        if line.startswith("■"):
            active = "Wanted, nobody on it" in line
        elif line.startswith("━━"):
            active = False
        elif active:
            out.append(line)
    return "\n".join(out)


contains(nobody(), "REQ-1")
loom("order", "REQ-1", "--as", "developer")
contains(loom("show", "REQ-1"), "owner: developer")
contains(loom("show", "REQ-1"), "status: wanted")
absent(nobody(), "REQ-1")
refused(loom, "claim", "REQ-1", "--as", "other")
contains(loom("show", "REQ-1"), "owner: developer")
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card on the page is self-contained.",
)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/page-self-sufficient.py")
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n")
loom("set", "REQ-1", "traced=yes")
loom(
    "set",
    "REQ-1",
    "design_by=quantuzo",
    "scenarios_by=quantuzo",
    "status=building",
    env={"LOOM_GATE_BY": "quantuzo"},
)
contains(loom("show", "REQ-1"), "status: building")
refused(loom, "claim", "REQ-1", "--as", "other")
loom(
    "claim", "REQ-1", "--as", "other", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"}
)
contains(loom("show", "REQ-1"), "owner: other")
contains(loom("show", "REQ-1"), "status: building")
