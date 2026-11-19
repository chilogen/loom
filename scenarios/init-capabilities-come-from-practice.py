# Scenario: a custom practice's metadata supplies its relevant and recommended capabilities; catalog inspection creates no project, while explicit with/without overrides produce exactly the recorded module selection
# Checks: REQ-43 Design 1-5
from lib import *
import tomllib


practice = Path(str(GAME) + ".capability-practice/desk")
(practice / "scaffold").mkdir(parents=True)
write(
    practice / "module.toml",
    'name = "desk"\n'
    'version = "0.0.1"\n'
    'summary = "manuscripts go through an editorial desk"\n'
    'requires = ["dev"]\n\n'
    '[init]\n'
    'capabilities = ["prototype", "playtest-kit"]\n'
    'recommended = ["prototype"]\n',
)
write(practice / "scaffold/loom.toml", 'modules = ["dev"]\n')

out = command([
    sys.executable, LOOM / "loom.py", "init", "--practice", practice,
    "--list-capabilities",
])
contains(out, "prototype")
contains(out, "recommended")
contains(out, "playtest-kit")
contains(out, "available")
assert not Path("--list-capabilities").exists()

target = Path(str(GAME) + ".capability-overrides")
out = command([
    sys.executable, LOOM / "loom.py", "init", target, "--practice", practice,
    "--without", "prototype", "--with", "playtest-kit",
])
contains(out, "prototype")
contains(out, "not enabled")
contains(out, "playtest-kit")
contains(out, "enabled")

config = tomllib.loads((target / "loom.toml").read_text())
assert config["modules"] == ["dev", "playtest-kit"], config["modules"]
os.chdir(target)
enabled = {line.split()[1] for line in loom("modules").splitlines() if line.startswith("●")}
assert enabled == {"core", "dev", "desk", "playtest-kit"}, enabled
loom("check")

