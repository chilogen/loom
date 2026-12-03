# Scenario: a requirement refined in conversation (its wanted, design and scenarios written, the design confirmed and the scenarios approved by a human) stays "wanted" with nobody on it; refining isn't starting. With both gates passed it can enter building unclaimed, and taking it then records only who
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — each verb changes only what it names: writing changes content, claiming records who
from lib import *
import re

framework()
loom("new", "requirement", "readable page")


def untouched():
    out = loom("show", "REQ-1")
    contains(out, "status: wanted")
    assert re.search(r"^owner: *$", out, re.M)


loom(
    "write",
    "REQ-1",
    "want",
    input="Judgment cards can be read without opening other files.",
)
untouched()
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card on the page is self-contained.",
)
untouched()
contains(loom("next", "human"), "REQ-1")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
untouched()
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/page-self-sufficient.py")
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n")
loom("set", "REQ-1", "traced=yes")
untouched()
loom("set", "REQ-1", "scenarios_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
untouched()
absent(loom("next", "human"), "REQ-1")
contains(loom("next"), "REQ-1")
loom("set", "REQ-1", "status=building")
out = loom("show", "REQ-1")
contains(out, "status: building")
assert re.search(r"^owner: *$", out, re.M)
loom("order", "REQ-1", "--as", "developer")
contains(loom("show", "REQ-1"), "owner: developer")
contains(loom("show", "REQ-1"), "status: building")
