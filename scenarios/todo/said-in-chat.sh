# Scenario: when a human says "approved" in conversation, an Agent can post it on their behalf; the ledger records it as by proxy, not by hand
# Checks: design/posting.md "Trust first", "Doing and judging each have their own entry"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
thread_in_review
token=$(ex order THREAD-0002 --as designer | jget token)
LOOM_ORDER=$token LOOM_GATE_BY=director ex set THREAD-0002 status=production approved_by=director >/dev/null || fail "the human said approved, yet the Agent can't post it by proxy"
ex show THREAD-0002 | grep -q "status: production" || fail "after posting by proxy, the thread didn't enter production"
ex history THREAD-0002 | grep -q "by proxy" || fail "the ledger didn't record that this judgment was stated by an Agent by proxy"
ex history THREAD-0002 | grep -q "by hand" && fail "a judgment made by proxy was recorded as by hand"
ex next human | grep -q "THREAD-0002" && fail "the finalization card is still there after posting by proxy"
exit 0
