# Scenario: initializing the bundled game practice enables its recommended prototype capability, shows every relevant capability and how to enable the rest, and records the resolved selection in loom.toml
# Checks: REQ-43 Design 1-4
from lib import *
import tomllib


target = Path(str(GAME) + ".capability-defaults")
out = command([sys.executable, LOOM / "loom.py", "init", target])

for name in ("prototype", "playtest-kit", "asset-pipeline", "perf-budget", "release-assets"):
    contains(out, name)
contains(out, "recommended")
contains(out, "available")
contains(out, "loom enable playtest-kit")
contains(out, "fill in project/art-direction.md")

config = tomllib.loads((target / "loom.toml").read_text())
assert config["modules"] == ["dev", "game-dev", "prototype"], config["modules"]

os.chdir(target)
enabled = {line.split()[1] for line in loom("modules").splitlines() if line.startswith("●")}
assert enabled == {"core", "dev", "game-dev", "prototype"}, enabled
loom("check")

