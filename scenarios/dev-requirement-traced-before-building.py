# Scenario: in a dev project, a new requirement shows a Trace section above Design and a traced field; the developer role says to trace touched files with ./loom trace before designing; with both human gates passed, status=building is still refused until Trace is written and traced=yes, each refusal naming ./loom trace, ./loom write <ID> trace and ./loom set <ID> traced=yes; traced accepts only yes; once traced, building needs no extra human judgment
# Checks: REQ-49 Design 1 "Requirement template", 2 "Developer role", 3 "Entry condition on wanted → building"
from lib import *

plain = Path(str(GAME) + ".dev-trace")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)

loom("new", "requirement", "readable page")
overview = loom("show", "REQ-1")
contains(overview, "traced:")
parts = overview.split("# Parts", 1)[1]
contains(parts, "trace ")
assert parts.index("trace ") < parts.index("design "), parts

role = loom("role", "loom-developer")
contains(role, "./loom trace")
contains(role, "traced=yes")

order = json.loads(loom("order", "REQ-1", "--as", "developer"))
contains(order["context"], "trace ")
e = {"LOOM_ORDER": order["token"]}
human = {"LOOM_GATE_BY": "quantuzo"}
os.chdir(Path(order["workspace"]))

contains(loom("show", "REQ-1", "trace"), "./loom trace")

loom("write", "REQ-1", "design", input="Every page reads on its own.\n", env=e)
loom("write", "REQ-1", "scenarios", input="- a reader finds the title\n", env=e)
loom("set", "REQ-1", "design_by=quantuzo", env=human)
loom("set", "REQ-1", "scenarios_by=quantuzo", env=human)


def cards():
    return {c["gate"] for c in json.loads(loom("next", "human", "--json"))["judgments"] if c["id"] == "REQ-1"}


assert cards() == set(), cards()

out = refused(loom, "set", "REQ-1", "status=building", env=e)
for hint in ("./loom trace", "./loom write REQ-1 trace", "./loom set REQ-1 traced=yes"):
    contains(out, hint)
contains(loom("show", "REQ-1"), "status: wanted")

contains(refused(loom, "set", "REQ-1", "traced=true", env=e), "yes")

loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "./loom set REQ-1 traced=yes")

loom("set", "REQ-1", "traced=yes", env=e)
assert cards() == set(), cards()
loom("set", "REQ-1", "status=building", env=e)
contains(loom("show", "REQ-1"), "status: building")
contains(loom("show", "REQ-1", "trace"), "Greenfield")
