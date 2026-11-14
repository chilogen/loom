# Scenario: whoever finds that the code doesn't do what a human already judged posts a defect in one command, even while holding an order for something else; the defect waits, unclaimed, in the to-dos, nobody stops for a human, and the order at hand is untouched
# Checks: REQ-24 Design "A defect is a core deliverable; each practice adds how it's accepted"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
echo "Every judgment card on the page is self-contained." | ./loom write REQ-1 design >/dev/null || fail "can't write the design"
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "the human can't confirm the design"
./loom new requirement "something else" >/dev/null || fail "can't create requirements"
token=$(./loom order REQ-2 --as developer | jget token) || fail "can't take the order for REQ-2"

# Found while working on REQ-2: one command, carrying the order at hand
out=$(LOOM_ORDER=$token ./loom new defect "a judgment card sends you to another file" --set violates=REQ-1 \
  --set repro="./loom next human --json → the basis says 'see design/x.md'; expected the text itself" 2>&1) || fail "the defect couldn't be posted in one command: $out"
./loom show FIX-1 | grep -q "status: open" || fail "a new defect isn't \"open\""
./loom show FIX-1 | grep -Eq "^owner: *[^ ]" && fail "posting a defect claimed it: whoever posts doesn't have to fix it"
./loom show REQ-2 | grep -q "owner: developer" || fail "posting a defect changed who is on the order at hand"
echo "Still on it." | LOOM_ORDER=$token ./loom write REQ-2 want >/dev/null || fail "after posting a defect, the order at hand can no longer post"

# It waits for someone to fix it, not for a human
./loom next | grep -q "FIX-1" || fail "the defect nobody is on isn't in the to-dos"
./loom next human | grep -q "FIX-1" && fail "a just-posted defect waits on a human"
exit 0
