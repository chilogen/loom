# Scenario: with playtest-kit enabled, a build refuses to become ready on a commit that isn't on main (a requirement's unlanded work, or none at all) and stays building; on a commit on main it becomes ready, and from then on its commit can't be changed
# Checks: REQ-35 Design 4 "A build's commit must be on main when it becomes ready and can't change after that"
from lib import *

loom("enable", "playtest-kit")
git("add", "-A")
git("commit", "-q", "-m", "playtest capability")
played = git("rev-parse", "main").strip()
write("game/menu.txt", "menu\n")
git("add", "-A")
git("commit", "-q", "-m", "a later commit on main")
later = git("rev-parse", "main").strip()

# A requirement's work that hasn't landed.
id = loom("new", "requirement", "parry").split()[0]
order = json.loads(loom("order", id, "--as", "developer"))
ws = Path(order["workspace"])
write(ws / "game/parry.txt", "parry\n")
git("add", "-A", cwd=ws)
git("commit", "-q", "-m", f"[{id}] parry, not landed", cwd=ws)
unlanded = git("rev-parse", "HEAD", cwd=ws).strip()

build = loom("new", "build", "v0.1.0").split()[0]
refused(loom, "set", build, "status=ready")
contains(loom("show", build), "status: building")
contains(refused(loom, "set", build, f"commit={unlanded}", "status=ready"), unlanded[:7])
contains(loom("show", build), "status: building")

loom("set", build, f"commit={played}", "status=ready")
contains(loom("show", build), "status: ready")
refused(loom, "set", build, f"commit={later}")
out = loom("show", build)
contains(out, f"commit: {played}")
absent(out, later)
loom("check")
