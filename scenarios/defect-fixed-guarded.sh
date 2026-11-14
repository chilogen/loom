# Scenario: in the framework repository a defect is fixed only when its Guard section lists the guarding scenarios, a human approved that section (again, if it changed), the fixer says what caused it, and all scenarios pass; the evidence is recorded by the program
# Checks: REQ-24 Design "Core's entry conditions"; "loom-dev: a defect is fixed when its guarding scenario is approved and all scenarios pass"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
echo "Every judgment card on the page is self-contained." | ./loom write REQ-1 design >/dev/null
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "the human can't confirm the design"
./loom new defect "a card sends you to another file" --set violates=REQ-1 --set repro="./loom next human → expected X, saw Y" >/dev/null ||
  fail "can't post the defect"

# Taking it is claiming: it records who, the status stays
token=$(./loom order FIX-1 --as developer | jget token) || fail "can't take a defect's order"
./loom show FIX-1 | grep -q "owner: developer" || fail "taking the defect's order didn't record who is on it"
./loom show FIX-1 | grep -q "status: open" || fail "taking the defect's order changed its status"
git switch -q -c fix/FIX-1
fix() { LOOM_ORDER=$token ./loom set FIX-1 status=fixed "$@" 2>&1; }
guard() { echo "$1" | LOOM_ORDER=$token ./loom write FIX-1 guard >/dev/null || fail "can't write the Guard section"; }
LOOM_ORDER=$token ./loom add FIX-1 thought text="the second card was never computed" by=developer >/dev/null ||
  fail "a defect has nowhere to record the fixer's thoughts"

# Nothing guards it and nobody said what caused it
out=$(fix) && fail "a defect with no guard and no cause went to \"fixed\""
echo "$out" | grep -qi "guard" || fail "the refusal doesn't say the Guard section is missing: $out"
echo "$out" | grep -q "caused_by" || fail "the refusal doesn't say caused_by is missing: $out"

# The guarding scenario waits on a human; the approval holds only for the section as seen
guard "- scenarios/todo/card-self-sufficient.sh: a card's basis is the text itself (fails before the fix)"
./loom next human | grep -q "FIX-1" || fail "the guarding scenario isn't waiting on a human"
fix caused_by=REQ-1 | grep -q "scenario_by" || fail "nobody approved the guarding scenario, yet the refusal doesn't say so"
LOOM_GATE_BY=quantuzo ./loom set FIX-1 scenario_by=quantuzo >/dev/null || fail "the human can't approve the guarding scenario"
./loom show FIX-1 | grep -q "status: open" || fail "approving the guarding scenario changed the defect's status"
./loom next human | grep -q "FIX-1" && fail "still waiting on a human after the guarding scenario was approved"
guard "- scenarios/todo/card-self-sufficient.sh: a card's basis is the text itself, also for scenarios (fails before the fix)"
./loom next human | grep -q "FIX-1" || fail "the Guard section changed after approval, but it isn't waiting to be approved again"
LOOM_GATE_BY=quantuzo ./loom set FIX-1 scenario_by=quantuzo >/dev/null || fail "the human can't approve the changed guard again"

# What caused it must be something real, or "unknown"
fix caused_by=REQ-9 >/dev/null && fail "caused_by points at nothing, yet the defect went to \"fixed\""

# Fixed only when all scenarios pass; the evidence is produced by the program
verify false
fix caused_by=REQ-1 | grep -q "scenario" || fail "the scenarios didn't all pass, yet the defect is fixed"
./loom show FIX-1 | grep -q "status: open" || fail "the defect's status changed after being refused"
verify true
fix caused_by=REQ-1 >/dev/null || fail "everything is in place, yet the defect can't be fixed"
./loom show FIX-1 | grep -q "status: fixed" || fail "the defect isn't \"fixed\""
./loom show FIX-1 | grep -q "caused_by: REQ-1" || fail "the defect doesn't record what caused it"
./loom show FIX-1 | grep -q "All scenarios pass" || fail "the defect didn't record the evidence that the scenarios passed"
./loom next | grep -q "FIX-1" && fail "a fixed defect is still in the to-dos"
exit 0
