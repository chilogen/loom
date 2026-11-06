"""build:ready hook: run the performance capture command and compare against the budget."""
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

root = Path(os.environ["LOOM_ROOT"])
cmd = os.environ.get("LOOM_CFG_COMMAND", "").strip()
if not cmd:
    sys.exit("no capture command configured: set [module.perf-budget] command in loom.toml")
budget_file = root / "project" / "perf-budget.toml"
if not budget_file.is_file():
    sys.exit("project/perf-budget.toml is missing")
budget = tomllib.loads(budget_file.read_text(encoding="utf-8"))
r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True)
if r.returncode != 0:
    sys.exit(f"capture command failed:\n{r.stderr.strip()}")
try:
    metrics = json.loads(r.stdout)
except json.JSONDecodeError:
    sys.exit(f"capture command didn't output JSON:\n{r.stdout[:500]}")
fails = []
for key, limit in budget.items():
    name, _, bound = key.rpartition("_")
    if bound not in ("max", "min"):
        continue
    if name not in metrics:
        fails.append(f"missing metric {name}")
    elif (bound == "max" and metrics[name] > limit) or (bound == "min" and metrics[name] < limit):
        fails.append(f"{name} = {metrics[name]} (budget {bound} {limit})")
print("Metrics: " + json.dumps(metrics, ensure_ascii=False))
if fails:
    sys.exit("over performance budget:\n" + "\n".join(fails))
