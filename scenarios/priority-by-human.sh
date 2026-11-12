# Scenario: humans decide what goes first: an Agent can't fill priority; once a human sets it, ./loom next sorts by it and unset ones come after
# Checks: design/project.md "Rules that hold on both sides exist only once" (priority is set by humans)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
for t in dash parry mirror-wall; do ./loom new thread "$t" >/dev/null || fail "can't create a thread"; done
order() { ./loom next ideation | grep -o 'THREAD-000[0-9]' | tr '\n' ' '; }
files() { find .ledger/pipeline/threads -maxdepth 1 -type f -name '*.md' -printf '%f\n' | sort | tr '\n' ' '; }
[ "$(order)" = "THREAD-0001 THREAD-0002 THREAD-0003 " ] || fail "with no human-set priority, to-dos aren't in the order raised: $(order)"
[ "$(files)" = "4-THREAD-0001.md 4-THREAD-0002.md 4-THREAD-0003.md " ] || fail "files without a set priority aren't in tier 4: $(files)"

out=$(./loom set THREAD-0003 priority=high 2>&1) && fail "no human set it, yet priority was filled in"
echo "$out" | grep -q "LOOM_GATE_BY" || fail "when refused, it doesn't say priority must be set by a human"
./loom new thread "double jump" --set priority=high >/dev/null 2>&1 && fail "an Agent filled in priority on the side when creating"
./loom set THREAD-0001 priority=urgent >/dev/null 2>&1 && fail "priority accepted an unknown value"

LOOM_GATE_BY=amy ./loom set THREAD-0003 priority=high >/dev/null || fail "a human set the priority, but it can't be recorded"
LOOM_GATE_BY=amy ./loom set THREAD-0001 priority=low >/dev/null || fail "a human set the priority, but it can't be recorded"
[ "$(order)" = "THREAD-0003 THREAD-0001 THREAD-0002 " ] || fail "next didn't sort by the human-set priority (high, mid, low, unset last): $(order)"
[ "$(files)" = "1-THREAD-0003.md 3-THREAD-0001.md 4-THREAD-0002.md " ] || fail "the folder isn't sorted by the human-set priority: $(files)"
./loom history THREAD-0003 | grep -q "amy" || fail "the timeline didn't record who set the priority"
exit 0
