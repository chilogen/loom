# Scenario: humans decide what goes first: an Agent can't fill priority; once a human sets it, ./loom next sorts by it and unset ones come after
# Checks: design/project.md "Rules that hold on both sides exist only once" (priority is set by humans)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
for t in dash parry mirror-wall; do ./loom new thread "$t" >/dev/null || fail "can't create a thread"; done
order() { ./loom next ideation | grep -oE 'THREAD-[0-9]+' | tr '\n' ' '; }
files() { find .ledger/pipeline/threads -maxdepth 1 -type f -name '*.md' -printf '%f\n' | sort | tr '\n' ' '; }
[ "$(order)" = "THREAD-1 THREAD-2 THREAD-3 " ] || fail "with no human-set priority, to-dos aren't in the order raised: $(order)"
[ "$(files)" = "4-THREAD-1-dash.md 4-THREAD-2-parry.md 4-THREAD-3-mirror-wall.md " ] || fail "files without a set priority aren't in tier 4: $(files)"

out=$(./loom set THREAD-3 priority=high 2>&1) && fail "no human set it, yet priority was filled in"
echo "$out" | grep -q "LOOM_GATE_BY" || fail "when refused, it doesn't say priority must be set by a human"
./loom new thread "double jump" --set priority=high >/dev/null 2>&1 && fail "an Agent filled in priority on the side when creating"
./loom set THREAD-1 priority=urgent >/dev/null 2>&1 && fail "priority accepted an unknown value"

LOOM_GATE_BY=amy ./loom set THREAD-3 priority=high >/dev/null || fail "a human set the priority, but it can't be recorded"
LOOM_GATE_BY=amy ./loom set THREAD-1 priority=low >/dev/null || fail "a human set the priority, but it can't be recorded"
[ "$(order)" = "THREAD-3 THREAD-1 THREAD-2 " ] || fail "next didn't sort by the human-set priority (high, mid, low, unset last): $(order)"
[ "$(files)" = "1-THREAD-3-mirror-wall.md 3-THREAD-1-dash.md 4-THREAD-2-parry.md " ] || fail "the folder isn't sorted by the human-set priority: $(files)"
./loom history THREAD-3 | grep -q "amy" || fail "the timeline didn't record who set the priority"
exit 0
