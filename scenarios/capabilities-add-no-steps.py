# Scenario: with every game capability enabled (prototype, playtest-kit, asset-pipeline, perf-budget, release-assets), requirements and defects keep exactly dev's statuses and gates, and a requirement that touches none of them lands with dev's steps alone, as one commit on main
# Checks: REQ-35 Design invariant "attaches only at four engine points … enabling one adds nothing to a requirement that doesn't touch it"
from lib import *

CAPABILITIES = ("prototype", "playtest-kit", "asset-pipeline", "perf-budget", "release-assets")


def shared():
    """What a requirement and a defect go through: their statuses and the human judgments between them."""
    kinds = json.loads(loom("export", "--schema"))["kinds"]
    return {name: json.dumps({k: kinds[name][k] for k in ("statuses", "terminal", "gates")}, sort_keys=True)
            for name in ("requirement", "defect")}


before = shared()
p = Path("loom.toml")
p.write_text(p.read_text() + f'\n[module.release-assets]\nbackend = "dir"\ndir = "{GAME}.assets"\n')
for name in CAPABILITIES:
    loom("enable", name)
git("add", "-A")
git("commit", "-q", "-m", "every game capability")
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev", "game-dev", *CAPABILITIES}, enabled
after = shared()
for name in before:
    assert after[name] == before[name], f"{name} changed:\n{before[name]}\n→\n{after[name]}"
loom("check")

# The same steps as in a project with dev alone, nothing more.
human = {"LOOM_GATE_BY": "quantuzo"}
id = loom("new", "requirement", "a pause menu").split()[0]
order = json.loads(loom("order", id, "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", id, "design", input="Escape pauses the game.\n", env=e)
loom("write", id, "scenarios", input="- escape shows the menu\n", env=e)
loom("write", id, "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", id, "traced=yes", env=e)
loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", id, "status=building", env=e)
write("game/pause.txt", "pause\n")
git("add", "-A")
git("commit", "-q", "-m", f"[{id}] pause menu")
base = git("rev-parse", "main", cwd=GAME).strip()
loom("set", id, "status=done", env=e)
os.chdir(GAME)
assert git("rev-list", "--count", base + "..main").strip() == "1"
contains(loom("show", id), "status: done")
loom("check")
