# Scenario: completion refuses when an untracked file can affect acceptance but cannot land, leaving the deliverable unfinished and its branch intact
# Checks: FIX-25; REQ-28 Design "the full suite runs on exactly [the code that is squashed onto main]"
from lib import *

fw = framework().resolve()
verify("test -f untracked-source.txt")
loom("new", "requirement", "accepted source lands")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
branch = order["branch"]
e = {"LOOM_ORDER": order["token"]}

loom("write", "REQ-1", "design", input="The accepted source lands on main.", env=e, cwd=workspace)
loom("write", "REQ-1", "scenarios", input="- the accepted source is present on main\n", env=e, cwd=workspace)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e, cwd=workspace)
loom("set", "REQ-1", "traced=yes", env=e, cwd=workspace)
loom(
    "set",
    "REQ-1",
    "design_by=quantuzo",
    "scenarios_by=quantuzo",
    "status=building",
    env=dict(e, LOOM_GATE_BY="quantuzo"),
    cwd=workspace,
)

# Acceptance can see this file, but the committed branch tree that completion lands cannot.
write(workspace / "untracked-source.txt", "acceptance depends on this\n")
out = refused(loom, "set", "REQ-1", "status=done", env=e, cwd=workspace)
contains(out, "untracked-source.txt")
contains(out, "Commit first")
contains(loom("show", "REQ-1"), "status: building")
assert git("branch", "--list", branch).strip(), "completion deleted the unfinished branch"
assert workspace.exists(), "completion deleted a workspace containing untracked work"
refused(git, "cat-file", "-e", "main:untracked-source.txt")
