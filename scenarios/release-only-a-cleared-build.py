# Scenario: with playtest-kit enabled, ./loom release <version> <commit> refuses the commit of a build that isn't triaged yet and of a triaged build with critical feedback, naming the build and tagging nothing; the commit of a triaged build without critical feedback is tagged, even after main has moved on
# Checks: REQ-35 Design 4 "A release still needs a triaged build with no critical feedback"; Design 7 "One release … modules add conditions, never a release command of their own"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playtest-kit")
git("add", "-A")
git("commit", "-q", "-m", "playtest capability")


def build(version, severity, destination):
    """A build on main's current commit, played once, with one feedback item; returns its ID, still untriaged."""
    commit = git("rev-parse", "main").strip()
    id = loom("new", "build", version).split()[0]
    loom("set", id, f"commit={commit}", "status=ready")
    loom("add", id, "observation", f"commit={commit}", "by=Mia", "text=parried twice, then gave up")
    loom("add", id, "fb", f"severity={severity}", "text=the parry window feels random")
    loom("set", id, "status=feedback")
    return id, commit, destination


def triage(id, destination):
    loom("resolve", f"{id}#FB-1", destination, env=human)
    loom("set", id, "triaged_by=quantuzo", "status=triaged", env=human)


def tags():
    return git("tag", "--list").split()


critical, first, why = build("v0.1.0", "critical", "ignore: the parry is being redesigned")
contains(refused(loom, "release", "v0.1.0", first), critical)
assert "v0.1.0" not in tags(), tags()
triage(critical, why)
contains(refused(loom, "release", "v0.1.0", first), "FB-1")
assert "v0.1.0" not in tags(), tags()

write("game/parry.txt", "parry, steadier\n")
git("add", "-A")
git("commit", "-q", "-m", "a steadier parry")
cleared, played, why = build("v0.1.1", "minor", "ignore: within what we want")
triage(cleared, why)
write("game/menu.txt", "menu\n")
git("add", "-A")
git("commit", "-q", "-m", "main moves on")
loom("release", "v0.1.1", played)
assert git("rev-parse", "v0.1.1^{commit}").strip() == played, "the tag isn't on the build's commit"
assert "v0.1.0" not in tags(), tags()
loom("check")
