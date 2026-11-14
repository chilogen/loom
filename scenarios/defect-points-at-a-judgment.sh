# Scenario: a defect must point at something a human has judged and say how to reproduce it; a defect with no pointer, a pointer to nothing, to something nobody judged, or to a judgment that went stale is refused, nothing is posted, and the refusal says it isn't a defect
# Checks: REQ-24 Design "The pointer is a deliverable a human has judged"; "Engine: two generic points" (creating is entering the first status)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
design() { echo "$2" | ./loom write "$1" design >/dev/null || fail "can't write the design of $1"; }
./loom new requirement "judged" >/dev/null && design REQ-1 "Cards are self-contained."
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "the human can't confirm REQ-1's design"
./loom new requirement "not judged" >/dev/null && design REQ-2 "The page opens offline."
./loom new requirement "judged, then changed" >/dev/null && design REQ-3 "Cards sort by priority."
LOOM_GATE_BY=quantuzo ./loom set REQ-3 design_by=quantuzo >/dev/null || fail "the human can't confirm REQ-3's design"
design REQ-3 "Cards sort by priority, then by age."
repro="./loom next human → expected X, saw Y"
refused() {      # refused <why> <args…>: refused, and nothing posted
  out=$(./loom new defect "cards" "${@:2}" 2>&1) && fail "$1, yet the defect was posted"
  ./loom show FIX-1 >/dev/null 2>&1 && fail "$1: refused, yet FIX-1 is in the ledger"
  echo "$out"
}

refused "no pointer" --set repro="$repro" | grep -q "violates" || fail "the refusal doesn't ask for violates"
refused "no way to reproduce" --set violates=REQ-1 | grep -q "repro" || fail "the refusal doesn't ask for repro"
refused "it points at nothing" --set violates=REQ-9 --set repro="$repro" >/dev/null
refused "nobody judged what it points at" --set violates=REQ-2 --set repro="$repro" | grep -qi "isn't a defect" ||
  fail "pointing at something nobody judged, the refusal doesn't say it isn't a defect"
refused "the judgment it points at went stale" --set violates=REQ-3 --set repro="$repro" >/dev/null

# Pointing at a judgment, narrowed to one clause: posted, and the refusals used up no number
./loom new defect "cards" --set violates=REQ-1 --set at="design/project.md#Principles" --set repro="$repro" >/dev/null ||
  fail "a defect pointing at a confirmed design couldn't be posted"
./loom show FIX-1 | grep -q "violates: REQ-1" || fail "the defect doesn't record what it violates"
exit 0
