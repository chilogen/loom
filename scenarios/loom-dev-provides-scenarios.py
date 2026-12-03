# Scenario: the framework's loom-dev extension is the active scenario provider and exposes the Python state table; a listed draft lives only in the requirement workspace, landing is refused while it remains in scenarios/todo, moving the same file name to scenarios leaves approval current, and the landing puts only the active file on main where scenarios/run accepts it
# Checks: REQ-42 Design 1 "Human judgment and executable artifacts are separate records" and 8 "loom-dev is its scenario provider"
from lib import *

fw = framework().resolve()
human = {"LOOM_GATE_BY": "quantuzo"}

# Keep this scenario focused on the provider lifecycle rather than recursively running the full suite.
write("scenarios/run", '#!/usr/bin/env python3\nprint("fixture scenarios pass")\n')
os.chmod("scenarios/run", 0o755)
git("add", "scenarios/run")
git("commit", "-q", "-m", "scenario runner fixture")

inventory = loom("modules")
for need in ("scenario", "dev", "loom-dev", "active"):
    contains(inventory, need)
instructions = "\n".join((Path("AGENTS.md").read_text(), loom("role", "developer"), loom("guide", "loom")))
for need in ("ledger", "scenarios/todo/", "scenarios/", "scenarios/run", "main"):
    contains(instructions, need)

loom("new", "requirement", "provider lifecycle")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
os.chdir(workspace)
e = {"LOOM_ORDER": order["token"]}
listed = "- provider-lifecycle.py: the provider lifecycle is explicit"
loom("write", "REQ-1", "design", input="The provider lifecycle is explicit.\n", env=e)
loom("write", "REQ-1", "scenarios", input=listed + "\n", env=e)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", "REQ-1", "traced=yes", env=e)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", "REQ-1", "status=building", env=e)

draft = Path("scenarios/todo/provider-lifecycle.py")
draft.parent.mkdir(parents=True, exist_ok=True)
write(draft, "# provider lifecycle fixture\n")
git("add", "-A")
git("commit", "-q", "-m", "[REQ-1] draft scenario")

# A draft never leaks to main merely because acceptance otherwise passes.
problem = refused(loom, "set", "REQ-1", "status=done", env=e)
contains(problem, "provider-lifecycle.py")
contains(problem, "scenarios/todo")
contains(loom("show", "REQ-1"), "status: building")

active = Path("scenarios/provider-lifecycle.py")
draft.replace(active)
git("add", "-A")
git("commit", "-q", "-m", "[REQ-1] implement scenario")
absent(loom("next", "human"), "REQ-1")
contains(loom("show", "REQ-1", "scenarios"), listed)
loom("set", "REQ-1", "status=done", env=e)

os.chdir(fw)
assert Path("scenarios/provider-lifecycle.py").is_file()
assert not Path("scenarios/todo/provider-lifecycle.py").exists()
contains(loom("show", "REQ-1", "scenarios"), listed)
contains(loom("show", "REQ-1", "results"), "scenarios/run")
