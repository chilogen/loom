# Scenario: IDs aren't zero-padded: a new requirement is called REQ-1, likewise in ledger file names and commit messages; the padded form REQ-0001 isn't accepted, with no compatibility kept
# Checks: design/two-histories.md "What follows" (IDs not zero-padded)
# Approved: quantuzo
from lib import *
import re

framework()
out = loom("new", "requirement", "readable page")
assert re.search(r"\bREQ-1\b", out)
absent(out, "REQ-0001")
loom("new", "requirement", "opens offline")
contains(loom("show", "REQ-2"), "id: REQ-2")
contains(loom("show", "REQ-1"), "id: REQ-1")
assert re.search(
    r"REQ-1(-|\.md$)", git("ls-tree", "-r", "--name-only", "refs/loom/ledger"), re.M
)
refused(loom, "show", "REQ-0001")
absent(git("log", "--format=%B", "refs/loom/ledger"), "REQ-0")
refused(git, "grep", "-q", "REQ-0", "refs/loom/ledger")
