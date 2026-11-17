# Scenario: with playtest-kit enabled, a playtest observation names the commit played; a build whose observations name another commit can't move to feedback, naming that commit; a human's triage of one build doesn't carry over to a new build, and once a triaged build's feedback changes the triage card reappears and the build can't be released until a human triages it again
# Checks: REQ-35 Design 4 "an observation names the commit actually played; a judgment never carries over to another build or to changed feedback"; Design 7 "One release"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playtest-kit")
git("add", "-A")
git("commit", "-q", "-m", "playtest capability")
first = git("rev-parse", "main").strip()
write("game/parry.txt", "parry\n")
git("add", "-A")
git("commit", "-q", "-m", "parry")
second = git("rev-parse", "main").strip()

one = loom("new", "build", "v0.1.0").split()[0]
loom("set", one, f"commit={second}", "status=ready")
loom("add", one, "observation", f"commit={first}", "by=Mia", "text=no parry yet, dash only")
loom("add", one, "fb", "severity=minor", "text=dash is too short")
contains(refused(loom, "set", one, "status=feedback"), first[:7])
contains(loom("show", one), "status: ready")

# The same playtest, recorded against what was actually played.
two = loom("new", "build", "v0.1.0-b").split()[0]
loom("set", two, f"commit={first}", "status=ready")
loom("add", two, "observation", f"commit={first}", "by=Mia", "text=no parry yet, dash only")
loom("add", two, "fb", "severity=minor", "text=dash is too short")
loom("set", two, "status=feedback")
loom("resolve", f"{two}#FB-1", "ignore: tuned later", env=human)
loom("set", two, "triaged_by=quantuzo", "status=triaged", env=human)
absent(loom("next", "human"), two)

# A new build of a later commit: the triage of the earlier one says nothing about it.
three = loom("new", "build", "v0.2.0").split()[0]
loom("set", three, f"commit={second}", "status=ready")
loom("add", three, "observation", f"commit={second}", "by=Mia", "text=parried twice")
loom("add", three, "fb", "severity=minor", "text=parry flash is faint")
loom("set", three, "status=feedback")
refused(loom, "set", three, "status=triaged")
contains(loom("show", three), "status: feedback")
assert "triaged_by: quantuzo" not in loom("show", three)

# Feedback on the triaged build changes: its triage no longer counts.
loom("add", two, "fb", "severity=major", "text=dash cancels the jump")
out = loom("next", "human")
lines = out.splitlines()
heading = next((i for i, l in enumerate(lines) if "the basis changed" in l and two in "\n".join(lines[i:i + 4])), None)
assert heading is not None, out
refused(loom, "release", "v0.1.0", first)
assert "v0.1.0" not in git("tag", "--list").split()
loom("resolve", f"{two}#FB-2", "ignore: jump is being reworked", env=human)
loom("set", two, "triaged_by=quantuzo", env=human)
loom("release", "v0.1.0", first)
assert git("rev-parse", "v0.1.0^{commit}").strip() == first
