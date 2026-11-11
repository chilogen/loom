# Scenario: an implementer who took an order can start right away: creating the branch and worktree isn't refused because "the task is already claimed"
# Checks: design/posting.md "Order: one role, one ID, one claim" — taking an order is claiming
# Approved: quantuzo
. "$LOOM/scenarios/lib"
q() { ./loom "$@" >/dev/null || fail "./loom $* failed"; }
q new thread "dash"
q add THREAD-0001 fr text="pressing the dash key moves forward"
q add THREAD-0001 ac text="displacement equals the spec default (automated test)"
q set THREAD-0001 status=review
LOOM_GATE_BY=tester ./loom set THREAD-0001 status=production approved_by=tester >/dev/null || fail "finalization failed"
q new task "dash displacement" --from THREAD-0001
token=$(./loom order TASK-0001 --as implementer | jget token) || fail "can't take the order"
LOOM_ORDER=$token ./loom start TASK-0001 --worktree >/dev/null || fail "took the order but can't start work"
[ -d .worktrees/TASK-0001 ] || fail "the worktree for this task wasn't created"
LOOM_ORDER=$token ./loom start TASK-0001 --as xiaoming --worktree >/dev/null || fail "holding the order and giving another name got blocked by its own claim"
./loom show TASK-0001 | grep -q "owner: implementer" || fail "the claimant is no longer the order's role"
./loom start TASK-0001 --as xiaohong --worktree >/dev/null 2>&1 && fail "another session without an order took the task"
./loom start TASK-0001 --as implementer --worktree >/dev/null 2>&1 && fail "a session without an order took the task just by giving the same role name"
exit 0
