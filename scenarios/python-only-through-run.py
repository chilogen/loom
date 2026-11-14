# Scenario: a scenario started any way other than scenarios/run runs no step, says how to run it, and fails; started by run it works
# Checks: REQ-29 Design "Only `scenarios/run` runs a scenario"
# Approved: quantuzo
import os, subprocess, sys
from pathlib import Path
from lib import *

probe = Path(os.environ["GAME"]) / "probe.py"
probe.write_text('from lib import *\nloom("check")\nopen("ran", "w").write("x")\n')
bare = {k: v for k, v in os.environ.items() if k != RUN_MARK}
bare["PYTHONPATH"] = f"{os.environ['LOOM']}/scenarios"
r = subprocess.run(
    [sys.executable, str(probe)],
    env=bare,
    capture_output=True,
    text=True,
    cwd=os.environ["GAME"],
)
if r.returncode == 0:
    fail("a scenario started directly succeeded")
if "scenarios/run" not in r.stdout + r.stderr:
    fail(f"the refusal doesn't say to use scenarios/run: {r.stdout}{r.stderr}")
if Path("ran").exists():
    fail("a scenario started directly ran its steps before refusing")

out = subprocess.run(
    [f"{os.environ['LOOM']}/scenarios/run", str(probe)], capture_output=True, text=True
)
if "PASS probe" not in out.stdout:
    fail(
        f"the same scenario started by scenarios/run didn't pass: {out.stdout}{out.stderr}"
    )
