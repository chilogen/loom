# Scenario: every judgment put before a human can be read in full and made in one place: what to judge, on what basis, what each option leads to
# Checks: design/posting.md "Doing and judging each have their own entry", "./loom explains everything itself"
# Approved: awaiting human confirmation
. "$LOOM/scenarios/lib"
thread_in_review
card=$(ex next human --json | jget judgments.0)
echo "$card" | jget what | grep -q "THREAD-0002" || fail "the card doesn't say what is being judged"
echo "$card" | jget basis | grep -q "AC-1" || fail "the card doesn't show the basis of the judgment (the spec's acceptance criteria)"
echo "$card" | jget options.0.then | grep -q . || fail "the option doesn't say what happens after choosing it"
