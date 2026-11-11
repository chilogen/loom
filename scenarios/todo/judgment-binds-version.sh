# Scenario: if the spec is changed after a human approved it, the approval no longer counts and the finalization card reappears
# Checks: design/posting.md "Doing and judging each have their own entry" — a judgment only holds for the version seen at the time
# Approved: awaiting human confirmation
. "$LOOM/scenarios/lib"
thread_in_review
by_hand THREAD-0002 status=production || fail "the human can't approve on the page"
ex next human | grep -q "THREAD-0002" && fail "just approved, yet the finalization card is still there"
ex add THREAD-0002 fr text="bullets speed up after a successful parry" >/dev/null
ex next human | grep -q "THREAD-0002" || fail "the spec changed, but the finalization card didn't reappear"
ex next production | grep -q "THREAD-0002" && fail "a spec nobody approved is still moving into production"
exit 0
