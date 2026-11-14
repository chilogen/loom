# Scenario: in the framework repository a fixed defect lands like a done requirement: entering it gives it its own branch, and fixed squashes that branch into one commit "[FIX-n] <title>" on main and deletes it
# Checks: REQ-25 Design "loom-dev uses it for defects" (merge added to core's defect by an extension)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
verify true
./loom new requirement "readable page" >/dev/null && echo "Cards are self-contained." | ./loom write REQ-1 design >/dev/null &&
  LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "couldn't set up a requirement with a confirmed design"
./loom new defect "a card points elsewhere" --set violates=REQ-1 --set repro="./loom next human → expected X, saw Y" >/dev/null || fail "can't post the defect"

./loom enter FIX-1 >/dev/null || fail "a defect can't be entered, although loom-dev gave it a merge"
[ "$(git branch --show-current)" = "FIX-1-a-card-points-elsewhere" ] || fail "entering the defect didn't switch to its own branch: $(git branch --show-current)"
echo "fixed" > card.txt && git add card.txt && git commit -qm "fix the card" && git commit -q --allow-empty -m "second step"
echo "- scenarios/todo/card.sh" | ./loom write FIX-1 guard >/dev/null
LOOM_GATE_BY=quantuzo ./loom set FIX-1 scenario_by=quantuzo >/dev/null || fail "the human can't approve the guard"
./loom set FIX-1 status=fixed caused_by=REQ-1 >/dev/null || fail "the defect can't be fixed"

[ "$(git log -1 --format=%s main)" = "[FIX-1] a card points elsewhere" ] || fail "main's last commit isn't the defect's: $(git log -1 --format=%s main)"
git log --format=%s main | grep -q "fix the card" && fail "the defect's branch commits landed on main one by one instead of squashed"
git cat-file -e main:card.txt || fail "the fix isn't on main"
git rev-parse -q --verify refs/heads/FIX-1-a-card-points-elsewhere >/dev/null && fail "the defect's branch is still there after fixed"
./loom show FIX-1 | grep -q "^merged:" || fail "the ledger doesn't record which commit on main the fix became"
exit 0
