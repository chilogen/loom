# Scenario: an Agent can't approve finalization, only tell the human where to approve; it only counts once the human approves on the page, and the ledger records it was approved by hand
# Checks: design/posting.md "Doing and judging each have their own entry"
# Approved: awaiting human confirmation
. "$LOOM/scenarios/lib"
thread_in_review
token=$(ex order THREAD-0002 --as designer | jget token)
out=$(LOOM_ORDER=$token LOOM_GATE_BY=director ex set THREAD-0002 status=production approved_by=director 2>&1) && fail "an Agent approved finalization on the human's behalf"
echo "$out" | grep -q "waiting on you" || fail "when refused, it doesn't tell the Agent where to have the human approve"
ex next human | grep -q "THREAD-0002" || fail "this finalization card isn't in the list waiting on a human"
by_hand THREAD-0002 status=production || fail "the human can't approve on the page"
ex show THREAD-0002 | grep -q "status: production" || fail "after approval, the thread didn't enter production"
ex history THREAD-0002 | grep -q "by hand" || fail "the ledger didn't record that this judgment was made by the human by hand"
