# Scenario: with playtest-kit enabled, a feedback item becomes shared work only by a human's decision: deriving a defect or a requirement from it without one is refused and posts nothing; with one, a defect and a requirement are posted from two items, each names the build it came from, and each item's line points to it
# Checks: REQ-35 Design 4 "Feedback becomes a defect or a requirement, and a human decides which"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playtest-kit")
git("add", "-A")
git("commit", "-q", "-m", "playtest capability")

# What the parry should do, as a human confirmed it: what a defect points at.
parry = loom("new", "requirement", "parry").split()[0]
loom("write", parry, "design", input="A parry reflects the bullet within 9 frames.\n")
loom("set", parry, "design_by=quantuzo", env=human)

commit = git("rev-parse", "main").strip()
build = loom("new", "build", "v0.1.0").split()[0]
loom("set", build, f"commit={commit}", "status=ready")
loom("add", build, "observation", f"commit={commit}", "by=Mia", "text=parry missed at 8 frames; asked how to parry")
loom("add", build, "fb", "severity=major", "text=a parry at frame 8 doesn't reflect")
loom("add", build, "fb", "severity=minor", "text=players don't know parry exists")

defect = ["new", "defect", "a parry at frame 8 doesn't reflect", "--from", f"{build}#FB-1",
          "--set", f"violates={parry}", "--set", "repro=parry at frame 8 → the bullet hits"]
refused(loom, *defect)
refused(loom, "show", "FIX-1")
fix = loom(*defect, env=human).split()[0]
req = loom("new", "requirement", "teach the parry", "--from", f"{build}#FB-2", env=human).split()[0]

for id in (fix, req):
    contains(loom("show", id), build)
text = loom("show", build, "feedback")
fb = {l.split()[1]: l for l in text.splitlines() if l.startswith("- FB-")}
contains(fb["FB-1"], f"→ {fix}")
contains(fb["FB-2"], f"→ {req}")
loom("set", build, "status=feedback")
loom("set", build, "triaged_by=quantuzo", "status=triaged", env=human)
loom("check")
