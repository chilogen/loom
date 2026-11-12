"""Condition for a requirement entering "done" and for cutting a new version: all scenarios pass. When a requirement enters done and they pass, record this evidence in the requirement's "Results" — it is produced by a program, not reported by anyone."""
import os
import subprocess
import sys

import loom

cmd = os.environ.get("LOOM_CFG_VERIFY", "").strip()
if not cmd:
    sys.exit(0)
r = subprocess.run(cmd, shell=True, cwd=os.environ["LOOM_ROOT"], capture_output=True, text=True)
if r.returncode != 0:
    tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-30:])
    sys.exit(f"scenarios didn't all pass ({cmd}):\n{tail}")
if not os.environ.get("LOOM_ID"):          # cutting a new version: just pass
    sys.exit(0)
reg = loom.project()
d = loom.Pipeline(reg).get(os.environ["LOOM_ID"])
text = f"All scenarios pass (`{cmd}`, run by the program on entering done)"
if hasattr(loom, "record"):                # "Results" is a work record: write it where it belongs (ledger/work.py)
    loom.record(reg, d, "result", {"text": text})
else:                                      # the old engine this repository locks has no work records yet (delete this branch after the lock changes)
    loom.entry_add(d, reg.entry("requirement", "result"), {"text": text})
    loom.save_doc(d, {})
