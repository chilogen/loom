# Scenario: a requirement's Scenarios section names each scenario by its file name alone; once implemented the scenario moves from scenarios/todo/ to scenarios/, and neither the approved section nor the approval changes, while scenarios/run still runs it by that same name
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — the scenarios gate takes the section's text as its basis and a judgment holds for the version seen; approved scenarios stay in scenarios/ (REQ-1); guards FIX-19
# Approved: quantuzo
import shutil, subprocess
from lib import *

fw = framework().resolve()
loom("new", "requirement", "probe by name")
guidance = loom("show", "REQ-1").split("## Scenarios", 1)[1].split("\n## ", 1)[0]
absent(guidance, "scenarios/todo/")

listed = "- probe-by-name.py: a probe that passes"
loom("write", "REQ-1", "design", input="A probe.")
loom("write", "REQ-1", "scenarios", input=listed)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo",
     env={"LOOM_GATE_BY": "quantuzo"})

todo = fw / "scenarios/todo/probe-by-name.py"
todo.parent.mkdir(exist_ok=True)
todo.write_text('# Scenario: probe\n# Checks: probe\nfrom lib import *\nloom("check")\n')


def run_by_name():
    r = subprocess.run([str(fw / "scenarios/run"), "probe-by-name.py"],
                       capture_output=True, text=True, cwd=GAME)
    contains(r.stdout + r.stderr, "PASS probe-by-name")


run_by_name()
shutil.move(todo, fw / "scenarios/probe-by-name.py")
run_by_name()
contains(loom("show", "REQ-1"), listed)
absent(loom("next", "human"), "REQ-1")
