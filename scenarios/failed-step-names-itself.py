# Scenario: when a step in the middle of a scenario fails, the scenario stops there, and the report gives the scenario file and line, the command, its exit code and its output; a command expected to be refused fails the scenario if it succeeds
# Checks: REQ-29 Design "A step that fails stops the scenario and names itself"
# Approved: quantuzo
import os, subprocess
from pathlib import Path
from lib import *


def run_scenario(name, body):
    p = Path(os.environ["GAME"]) / f"{name}.py"
    p.write_text("# Scenario: probe\n# Checks: probe\nfrom lib import *\n" + body)
    r = subprocess.run(
        [f"{os.environ['LOOM']}/scenarios/run", str(p)], capture_output=True, text=True
    )
    return r.returncode, r.stdout + r.stderr


code, out = run_scenario(
    "midstep",
    'sh("echo before")\nsh("echo boom-output; exit 3")\nopen("after", "w").write("x")\nfail("never reached")\n',
)
if code == 0:
    fail("a scenario with a failing step in the middle passed")
for want in ("FAIL midstep", "midstep.py:5", "exit 3", "boom-output"):
    if want not in out:
        fail(f"the report doesn't contain {want!r}: {out}")
if "never reached" in out or Path("after").exists():
    fail("the scenario went on after the failed step")

code, out = run_scenario("surprise", 'refused(sh, "true")\n')
if code == 0:
    fail("a command expected to be refused succeeded, yet the scenario passed")

code, out = run_scenario(
    "expected",
    'out = refused(sh, "echo no-way >&2; exit 1")\nif "no-way" not in out:\n    fail("the refusal text isn\'t handed back")\n',
)
if code != 0:
    fail(f"a refused command that was refused failed the scenario: {out}")
