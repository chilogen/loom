# Scenario: no shell scenario or shell library remains, and scenarios/run doesn't accept one
# Checks: REQ-29 Design "One language: Python" (no compatibility kept)
# Approved: quantuzo
import os, subprocess
from pathlib import Path
from lib import *

root = Path(os.environ["LOOM"])
left = [
    str(p.relative_to(root))
    for p in (root / "scenarios").rglob("*")
    if p.suffix == ".sh" or p.name == "lib"
]
if left:
    fail(f"shell scenario files remain: {left}")
for need in ("scenarios/run", "scenarios/lib.py"):
    if not (root / need).is_file():
        fail(f"{need} is missing")
if "python" not in (root / "scenarios/run").read_text().splitlines()[0]:
    fail("scenarios/run isn't a Python program")

old = Path(os.environ["GAME"]) / "old.sh"
old.write_text("exit 0\n")
r = subprocess.run(
    [str(root / "scenarios/run"), str(old)], capture_output=True, text=True
)
if r.returncode == 0 or "PASS" in r.stdout:
    fail(f"scenarios/run accepted a shell scenario: {r.stdout}{r.stderr}")
