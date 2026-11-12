# Scenario: a task may be committed any number of times during development; once merged into main only one commit with the task ID remains, carrying pointers back to the ledger, and every line it changed traces back to that commit
# Checks: one piece of work has only one commit when merged (decided by the human in conversation on 2026-11-11), design/two-histories.md "When merging into main, the two histories point at each other"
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
(cd .worktrees/TASK-0001 && ./loom add TASK-0001 approach text="Move the position directly, no physics." >/dev/null &&
   ./loom add TASK-0001 evidence text="dash_test → 3 passed" >/dev/null && git add -A &&
   { git diff --cached --quiet || git commit -q -m "[TASK-0001] work record"; }) || fail "can't record approach and evidence in the task's workspace"
q set TASK-0001 status=review
q add TASK-0001 review by=rev verdict=pass
q set TASK-0001 status=done
q finish TASK-0001
q finish THREAD-0001
subjects=$(git log main --no-merges --format=%s -- game/dash.txt)
[ "$(echo "$subjects" | wc -l)" = 1 ] || fail "this task has more than one commit on main:
$subjects"
echo "$subjects" | grep -q '^\[TASK-0001\]' || fail "that commit doesn't carry the task ID: $subjects"
c=$(git log main --no-merges --format=%H -- game/dash.txt)
[ "$(git log -1 --format='%(trailers:key=Loom-Id,valueonly)' "$c")" = "TASK-0001" ] || fail "the task's commit doesn't point back to the task: $(git log -1 --format=%B "$c")"
git merge-base --is-ancestor "$(git log -1 --format='%(trailers:key=Loom-Ledger,valueonly)' "$c")" refs/loom/ledger || fail "the task's commit doesn't point back to the ledger at the moment of merging"
[ "$(git blame -s main -- game/dash.txt | cut -d' ' -f1 | sort -u | wc -l)" = 1 ] || fail "the three lines don't trace back to the same commit"
[ "$(wc -l < game/dash.txt)" = 3 ] || fail "content incomplete after merging"
