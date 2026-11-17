"""Condition for landing (a requirement entering "done", a defect "fixed"): the project's acceptance command ([module.dev] verify) passes.
Its evidence is produced by a program and recorded in "Results"; with no command set it goes through, and "Results" says no program checked it."""
import os
import subprocess
import sys

import loom

cmd = os.environ.get("LOOM_CFG_VERIFY", "").strip()
if cmd:
    r = subprocess.run(cmd, shell=True, cwd=os.environ["LOOM_ROOT"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"acceptance didn't pass (`{cmd}`):\n{(r.stdout + r.stderr).strip()}")
    text = f"Acceptance passed (`{cmd}`, run by the program on landing)"
else:
    text = "Landed with no program checking acceptance: loom.toml [module.dev] verify is not set"
if os.environ.get("LOOM_ID"):
    reg = loom.project()
    loom.record(reg, loom.Pipeline(reg).get(os.environ["LOOM_ID"]), "result", {"text": text})
