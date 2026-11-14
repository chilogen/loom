# Scenario: turning down a defect is a human's judgment: an Agent can't drop one; when what was judged turns out unclear, a requirement is derived from the defect and a human drops it, and the timeline says who
# Checks: REQ-24 Design "Core's entry conditions" (dropped requires decided_by, filled only by a human)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
echo "Every judgment card on the page is self-contained." | ./loom write REQ-1 design >/dev/null
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "the human can't confirm the design"
./loom new defect "a card shows a diff" --set violates=REQ-1 --set repro="./loom open → a card shows a diff, not text" >/dev/null ||
  fail "can't post the defect"

./loom set FIX-1 status=dropped >/dev/null 2>&1 && fail "a defect was dropped with nobody deciding"
./loom set FIX-1 status=dropped decided_by=developer 2>&1 | grep -q "LOOM_GATE_BY" || fail "an Agent filled decided_by, or the refusal doesn't say a human must"
./loom show FIX-1 | grep -q "status: open" || fail "the refused drop changed the defect's status"

./loom new requirement "what counts as self-contained for a diff" --from FIX-1 >/dev/null || fail "can't derive a requirement from a defect"
./loom show REQ-2 | grep -q "FIX-1" || fail "the requirement doesn't record that it came from the defect"
LOOM_GATE_BY=quantuzo ./loom set FIX-1 status=dropped decided_by=quantuzo >/dev/null || fail "a human can't drop the defect"
./loom history FIX-1 | grep -q "quantuzo" || fail "the timeline doesn't say who dropped the defect"
./loom next | grep -q "FIX-1" && fail "a dropped defect is still in the to-dos"
exit 0
