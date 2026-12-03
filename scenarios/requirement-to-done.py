# Scenario: a requirement in the framework repository goes from wanted to done: starting is claiming, which records who and is visible from other branches, but doesn't change its status; without a human confirming the design and approving the scenarios it can't go from wanted to building; if the design changes after confirmation it must be confirmed again; it can't be done until all scenarios pass
# Checks: design/project.md "The framework development practice is the framework repository's own extension"
from lib import *

fw = framework().resolve()
loom("new", "requirement", "readable page")
contains(loom("show", "REQ-1"), "status: wanted")
contains(loom("next"), "REQ-1")
for entry in ("said", "thought", "change", "result"):
    contains(loom("add", "REQ-1"), entry)
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
token = order["token"]
e = {"LOOM_ORDER": token}


def section(name, text):
    loom("write", "REQ-1", name, input=text, env=e)


contains(loom("show", "REQ-1"), "owner: developer")
contains(loom("show", "REQ-1"), "status: wanted")
git("checkout", "-q", "-b", "elsewhere")
contains(loom("show", "REQ-1"), "owner: developer")
refused(loom, "claim", "REQ-1", "--as", "other")
loom("enter", "REQ-1")
os.chdir(order["workspace"])
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "Design")
section("design", "Every judgment card on the page is self-contained.")
contains(loom("next", "human"), "REQ-1")
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "design_by")
loom("set", "REQ-1", "design_by=quantuzo", env=dict(e, LOOM_GATE_BY="quantuzo"))
contains(loom("show", "REQ-1"), "status: wanted")
section(
    "design",
    "Every judgment card on the page is self-contained; the page must open offline.",
)
contains(loom("next", "human"), "again")
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
absent(loom("next", "human"), "again")
section("scenarios", "- scenarios/todo/page-self-sufficient.py")
section("trace", "Greenfield: touches no existing files.\n")
loom("set", "REQ-1", "traced=yes", env=e)
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "scenarios_by")
loom(
    "set",
    "REQ-1",
    "status=building",
    "scenarios_by=quantuzo",
    env=dict(e, LOOM_GATE_BY="quantuzo"),
)
contains(loom("show", "REQ-1"), "status: building")
contains(loom("show", "REQ-1"), "owner: developer")
verify("false")
contains(refused(loom, "set", "REQ-1", "status=done", env=e), "acceptance didn't pass (`false`)")
contains(loom("show", "REQ-1"), "status: building")
verify("true")
loom("set", "REQ-1", "status=done", env=e)
os.chdir(fw)
contains(loom("show", "REQ-1", "results"), "Acceptance passed (`true`")
assert list((fw / ".ledger/requirements").glob("5-REQ-1*.md"))
contains(loom("history", "REQ-1"), "by proxy")
absent(loom("next"), "REQ-1")
