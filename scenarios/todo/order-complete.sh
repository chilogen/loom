# Scenario: taking an order gives enough to start: role description, the context to use, where it may write, which model tier, the identity to post with
# Checks: design/posting.md "Order: one role, one ID, one claim"
# Approved: awaiting human confirmation
. "$LOOM/scenarios/lib"
order=$(ex order TASK-0004 --as implementer) || fail "can't take the order"
echo "$order" | jget role | grep -q . || fail "the order has no role description"
echo "$order" | jget context | grep -q "AC-" || fail "the order's context lacks the acceptance criteria this task must meet"
echo "$order" | jget writable | grep -q "TASK-0004" || fail "the order didn't limit writes to this task's worktree"
echo "$order" | jget model | grep -q . || fail "the order has no model tier"
token=$(echo "$order" | jget token)
LOOM_ORDER=$token ex add TASK-0004 progress text="starting" >/dev/null || fail "the identity holding the order can't post"
ex next production | grep -q "TASK-0004.*implementer" || fail "the board doesn't show this order is running"
