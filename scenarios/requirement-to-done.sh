# Scenario: a requirement in the framework repository goes from wanted to done: starting is claiming, visible from other branches; without a human confirming the design and approving the scenarios it can't go to building; if the design changes after confirmation it must be confirmed again; it can't be done until all scenarios pass
# Checks: design/project.md "The framework development practice is the framework repository's own extension"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
fw="$GAME.framework" && mkdir "$fw"
(cd "$LOOM" && git ls-files -co --exclude-standard -z | xargs -0 cp --parents -t "$fw")
cd "$fw" && git init -q -b main && git add -A && git commit -q -m "framework" || fail "the copy of the framework repository couldn't be set up"
echo ". $(git rev-parse HEAD)" > loom.lock && git commit -q -am "lock to one of its own commits"
export XDG_CACHE_HOME="$GAME.machine"
./loom setup >/dev/null || fail "./loom setup didn't succeed in the framework repository"
# Write content into a section of a requirement (Agents normally write it with an editor)
write() { python3 - "$1" "$2" "$3" <<'PY'
import sys
from pathlib import Path
id_, anchor, text = sys.argv[1:]
f = next(Path(".ledger").rglob(f"*-{id_}*.md"))
f.write_text(f.read_text(encoding="utf-8").replace(f"<!-- @{anchor} -->\n", f"<!-- @{anchor} -->\n{text}\n", 1), encoding="utf-8")
PY
}
verify() { sed -i '/^\[module.loom-dev\]/,$d' loom.toml; printf '\n[module.loom-dev]\nverify = "%s"\n' "$1" >> loom.toml; }   # what to run for acceptance at "done": defaults to scenarios/run

# Wanted: anyone can raise it, and it shows up in the to-dos
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
./loom show REQ-0001 | grep -q "status: wanted" || fail "a new requirement isn't \"wanted\""
./loom next | grep -q "REQ-0001" || fail "the to-dos don't have this requirement nobody has started"
./loom add REQ-0001 | grep -q "said" || fail "the requirement has nowhere to record the human's said words"
for e in thought change result; do ./loom add REQ-0001 | grep -q "$e" || fail "the requirement has nowhere to record $e"; done

# Starting is claiming; the claim is in the ledger, and other branches see the same copy
token=$(./loom order REQ-0001 --as developer | jget token) || fail "can't take the requirement's order"
./loom show REQ-0001 | grep -q "status: design" || fail "after starting, the requirement didn't enter \"in design\""
git checkout -q -b elsewhere
./loom show REQ-0001 | grep -q "status: design" || fail "on another branch you can't see that this requirement has been claimed"
./loom claim REQ-0001 --as other >/dev/null 2>&1 && fail "a requirement already claimed was claimed again on another branch"
git checkout -q main

# First gate: a human confirms the design
LOOM_ORDER=$token ./loom set REQ-0001 status=building 2>&1 | grep -q "Design" || fail "a requirement without a design went to \"building\""
write REQ-0001 design "Every judgment card on the page is self-contained."
./loom next human | grep -q "REQ-0001" || fail "the design awaiting confirmation isn't in the list waiting on a human"
LOOM_ORDER=$token ./loom set REQ-0001 status=building 2>&1 | grep -q "design_by" || fail "nobody confirmed the design, yet the requirement went to \"building\""
LOOM_ORDER=$token LOOM_GATE_BY=quantuzo ./loom set REQ-0001 design_by=quantuzo >/dev/null || fail "the human confirmed the design, but it can't be recorded"
./loom show REQ-0001 | grep -q "status: design" || fail "after the design is confirmed and before the scenarios are approved, the requirement isn't \"in design\""

# A confirmation only holds for the design seen at the time
write REQ-0001 design "Also: the page must open offline."
./loom next human | grep -q "again" || fail "the design changed after confirmation, but it isn't waiting for reconfirmation"
LOOM_GATE_BY=quantuzo ./loom set REQ-0001 design_by=quantuzo >/dev/null || fail "a human can't reconfirm the changed design"
./loom next human | grep -q "again" && fail "still waiting for reconfirmation after it was reconfirmed"

# Second gate: a human approves the scenarios
write REQ-0001 scenarios "- scenarios/todo/page-self-sufficient.sh"
LOOM_ORDER=$token ./loom set REQ-0001 status=building 2>&1 | grep -q "scenarios_by" || fail "nobody approved the scenarios, yet the requirement went to \"building\""
LOOM_ORDER=$token LOOM_GATE_BY=quantuzo ./loom set REQ-0001 status=building scenarios_by=quantuzo >/dev/null || fail "the human approved the scenarios, but the requirement can't go to \"building\""

# Entry condition for done: all scenarios pass; the evidence is produced by a program
verify false
LOOM_ORDER=$token ./loom set REQ-0001 status=done 2>&1 | grep -q "scenario" || fail "the scenarios didn't all pass, yet the requirement is done"
./loom show REQ-0001 | grep -q "status: building" || fail "the requirement's status changed after being refused"
verify true
LOOM_ORDER=$token ./loom set REQ-0001 status=done >/dev/null || fail "all scenarios pass, yet the requirement still can't be done"
./loom show REQ-0001 | grep -q "All scenarios pass" || fail "the requirement didn't record the evidence that the scenarios passed"
find .ledger/requirements -maxdepth 1 -name '5-REQ-0001*.md' | grep -q . || fail "the finished requirement didn't sort into tier 5"
./loom history REQ-0001 | grep -q "by proxy" || fail "the timeline didn't record the human's two judgments"
./loom next | grep -q "REQ-0001" && fail "a finished requirement is still in the to-dos"
exit 0
