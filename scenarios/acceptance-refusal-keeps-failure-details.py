# Scenario: when acceptance fails early and more than thirty PASS lines follow, the completion refusal retains the full failure report and leaves the requirement unfinished
# Checks: REQ-29 "A step that fails stops the scenario and names itself"; guards FIX-8
from lib import *

fw = framework().resolve()
loom("new", "requirement", "acceptance failures stay readable")
loom("enter", "REQ-1")
os.chdir(Path(str(fw) + "_worktree") / "REQ-1")
loom("write", "REQ-1", "design", input="Acceptance failures name their failing step.")
loom("write", "REQ-1", "scenarios", input="Acceptance reports keep the failing step visible.")
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n")
loom("set", "REQ-1", "traced=yes")
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo",
     env={"LOOM_GATE_BY": "quantuzo"})
loom("set", "REQ-1", "status=building")

# The configured acceptance command supplies a long failing report. Its output
# is a fixture; this scenario accepts the public completion command's response.
lines = [
    "FAIL early-scenario",
    "early-scenario.py:7",
    "command: ['./loom', 'check']",
    "exit code: 3",
    "original failure diagnostic",
    *[f"PASS later-scenario-{number}" for number in range(40)],
]
write("acceptance-output.py", "import sys\nprint(" + repr("\n".join(lines)) + ")\n"
      "print('acceptance stderr diagnostic', file=sys.stderr)\nsys.exit(1)\n")
git("add", "acceptance-output.py")
git("commit", "-qm", "acceptance output fixture")
verify("python3 acceptance-output.py")

out = refused(loom, "set", "REQ-1", "status=done")
contains(out, "acceptance didn't pass (`python3 acceptance-output.py`)")
for line in [*lines, "acceptance stderr diagnostic"]:
    contains(out, line)
record = loom("show", "REQ-1")
contains(record, "status: building")
absent(record, "merged:")
absent(loom("show", "REQ-1", "results"), "Acceptance passed")
