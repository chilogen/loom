# Scenario: an independent all-pass acceptance run for an unmerged candidate permits that requirement to land but creates no playtest build or human feedback, while later playtest observations on main create future work and affect release without changing the earlier candidate verdict
# Checks: REQ-46 Design "Conformance review is not exploratory playtesting"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
for module in ("playable-acceptance", "playtest-kit"):
    loom("enable", module)
git("add", "-A")
git("commit", "-q", "-m", "acceptance and playtesting")

rid = loom("new", "requirement", "cross the ramp").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="The player can drive the cart across the ramp.\n", env=de)
loom("write", rid, "scenarios", input="- cross-ramp — the cart reaches the far side under player control\n", env=de)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)
write("game/ramp.txt", "crossable\n")
git("add", "-A")
git("commit", "-q", "-m", "ramp candidate")

acceptance = loom("acceptance", "submit", rid, env=de).split()[0]
review = json.loads(loom("order", acceptance, "--as", "play-acceptor"))
ae = {"LOOM_ORDER": review["token"]}
loom("add", acceptance, "assessment", "scenario=cross-ramp", "outcome=pass", "observation=cart reached the far side", env=ae)
loom("set", acceptance, "status=passed", env=ae)
loom("set", rid, "status=done", env=de)
os.chdir(GAME)
landed = git("rev-parse", "main").strip()
absent(loom("board"), "BUILD-")

# Human exploration is a different record and may discover work beyond the accepted requirement.
build = loom("new", "build", "ramp playtest").split()[0]
loom("set", build, f"commit={landed}", "status=ready")
loom("add", build, "observation", f"commit={landed}", "by=Mia", "text=crossed the ramp repeatedly")
loom("add", build, "fb", "severity=minor", "text=the landing feels abrupt")
loom("set", build, "status=feedback")
future = loom("new", "requirement", "soften the ramp landing", "--from", f"{build}#FB-1", env=human).split()[0]
contains(loom("show", future), build)
contains(loom("show", acceptance), "status: passed")
contains(refused(loom, "release", "v0.1.0", landed), build)

