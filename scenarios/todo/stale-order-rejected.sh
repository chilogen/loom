# Scenario: once an order has been taken over by someone else, the original executor can no longer post
# Checks: design/posting.md "Order" — when the claim lapses, the identity lapses with it
# Approved: awaiting human confirmation
. "$LOOM/scenarios/lib"
old=$(ex order TASK-0004 --as implementer | jget token)
new=$(LOOM_STALE_AFTER_HOURS=0 ex order TASK-0004 --as implementer --takeover | jget token) || fail "can't take over"
LOOM_ORDER=$old ex add TASK-0004 progress text="I'm still writing" >/dev/null 2>&1 && fail "the old executor can still post"
LOOM_ORDER=$new ex add TASK-0004 progress text="carrying on" >/dev/null || fail "the one who took over can't post"
