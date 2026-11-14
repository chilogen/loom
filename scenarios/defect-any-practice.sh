# Scenario: defects come with core, so a game project has them too: pointing at a finalized thread posts a defect; pointing at a thread nobody approved is refused
# Checks: REQ-24 Design "A defect is a core deliverable"; design/project.md "Rules that hold on both sides exist only once"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
repro="dash into a bullet → expected a parry flash, saw nothing"
ex new defect "parry flash missing" --set violates=THREAD-2 --set repro="$repro" >/dev/null 2>&1 &&
  fail "a defect pointing at a thread still in sketch (nobody approved it) was posted"
ex new defect "parry flash missing" --set violates=THREAD-1 --set repro="$repro" >/dev/null ||
  fail "in a game project, a defect pointing at a finalized thread couldn't be posted"
ex show FIX-1 | grep -q "status: open" || fail "the game project's defect isn't \"open\""
./loom new defect "no pointer" --set repro="$repro" >/dev/null 2>&1 && fail "a freshly generated game project posted a defect with no pointer"
exit 0
