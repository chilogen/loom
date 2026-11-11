# Scenario: the finalization card waits for a human; once the human approves on the page it counts, and the ledger records it was approved by hand
# Checks: design/posting.md "Doing and judging each have their own entry"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
thread_in_review
ex next human | grep -q "THREAD-0002" || fail "this finalization card isn't in the list waiting on a human"
by_hand THREAD-0002 status=production || fail "the human can't approve on the page"
ex show THREAD-0002 | grep -q "status: production" || fail "after approval, the thread didn't enter production"
ex history THREAD-0002 | grep -q "by hand" || fail "the ledger didn't record that this judgment was made by the human by hand"
ex next human | grep -q "THREAD-0002" && fail "the finalization card is still there after approval"
exit 0
