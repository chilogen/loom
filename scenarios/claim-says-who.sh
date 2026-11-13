# Scenario: claiming a requirement only records who is on it, whether it's wanted or already building: the status doesn't change, someone else can't claim it while the claimant is active, and a takeover after the claimant goes quiet changes only the owner; once claimed, it leaves the "Wanted, nobody on it" to-do list
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — starting is claiming, and claiming no longer moves status
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
# The rows of the "Wanted, nobody on it" list in ./loom next
nobody_on_it() { ./loom next | awk '/^■/ { on = /Wanted, nobody on it/; next } /^━━/ { on = 0 } on'; }
nobody_on_it | grep -q "REQ-1" || fail "a requirement nobody has claimed isn't in the \"Wanted, nobody on it\" list"

# Wanted: claiming records who, the status stays
./loom order REQ-1 --as developer >/dev/null || fail "can't take a wanted requirement's order"
./loom show REQ-1 | grep -q "owner: developer" || fail "claiming didn't record who is on it"
./loom show REQ-1 | grep -q "status: wanted" || fail "claiming moved the requirement out of \"wanted\""
nobody_on_it | grep -q "REQ-1" && fail "a claimed requirement is still in the \"Wanted, nobody on it\" list"
./loom claim REQ-1 --as other >/dev/null 2>&1 && fail "a requirement whose claimant is active was taken by someone else"
./loom show REQ-1 | grep -q "owner: developer" || fail "a refused claim changed who is on it"

# Building: the same; a takeover after the claimant goes quiet changes only who
echo "Every judgment card on the page is self-contained." | ./loom write REQ-1 design >/dev/null || fail "can't write the design"
echo "- scenarios/todo/page-self-sufficient.sh" | ./loom write REQ-1 scenarios >/dev/null || fail "can't write the scenarios"
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo scenarios_by=quantuzo status=building >/dev/null || fail "can't take the requirement to building"
./loom show REQ-1 | grep -q "status: building" || fail "the requirement didn't enter building"
./loom claim REQ-1 --as other >/dev/null 2>&1 && fail "a building requirement whose claimant is active was taken by someone else"
LOOM_STALE_AFTER_HOURS=0 ./loom claim REQ-1 --as other --takeover >/dev/null || fail "can't take over a building requirement whose claimant went quiet"
./loom show REQ-1 | grep -q "owner: other" || fail "the takeover didn't record the new claimant"
./loom show REQ-1 | grep -q "status: building" || fail "the takeover changed the requirement's status"
exit 0
