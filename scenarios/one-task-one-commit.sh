# Scenario: a task may be committed any number of times during development; once merged into main only one commit with the task ID remains, and every line it changed traces back to that commit
# Checks: one piece of work has only one commit when merged (decided by the human in conversation on 2026-11-11, not written into a design document)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
q() { ./loom "$@" >/dev/null || fail "./loom $* failed"; }
q new thread "dash"
q add THREAD-0001 fr text="pressing the dash key moves forward"
q add THREAD-0001 ac text="displacement equals the spec default (automated test)"
q set THREAD-0001 status=review
LOOM_GATE_BY=tester ./loom set THREAD-0001 status=production approved_by=tester >/dev/null || fail "finalization failed"
q new task "dash displacement" --from THREAD-0001
q start TASK-0001 --as dev --worktree
(cd .worktrees/TASK-0001 && mkdir -p game && for i in 1 2 3; do
   echo "line $i" >> game/dash.txt && git add game && git commit -q -m "[TASK-0001] commit $i during development"; done) || fail "can't commit on the task branch"
python3 - .ledger/pipeline/tasks/*-TASK-0001*.md <<'PY'
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
for anchor, text in (("@approach", "Move the position directly, no physics."), ("@evidence", "dash_test → 3 passed")):
    head, rest = s.split(f"<!-- {anchor} -->", 1)
    s = head + f"<!-- {anchor} -->\n{text}" + rest
open(p, "w", encoding="utf-8").write(s)
PY
q set TASK-0001 status=review
q add TASK-0001 review by=rev verdict=pass
q set TASK-0001 status=done
q finish TASK-0001
q finish THREAD-0001
subjects=$(git log main --no-merges --format=%s -- game/dash.txt)
[ "$(echo "$subjects" | wc -l)" = 1 ] || fail "this task has more than one commit on main:
$subjects"
echo "$subjects" | grep -q '^\[TASK-0001\]' || fail "that commit doesn't carry the task ID: $subjects"
[ "$(git blame -s main -- game/dash.txt | cut -d' ' -f1 | sort -u | wc -l)" = 1 ] || fail "the three lines don't trace back to the same commit"
[ "$(wc -l < game/dash.txt)" = 3 ] || fail "content incomplete after merging"
