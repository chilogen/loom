# Scenario: what others need to see right away in a requirement (said, design) goes into the ledger; how it was made (thoughts, changes) goes into the work record on the executor's branch, travelling with that branch's commits, invisible from other branches; even a long section is written only through ./loom
# Checks: design/two-histories.md "The ledger records only facts others need to see right away"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
token=$(./loom order REQ-0001 --as developer | jget token) || fail "can't take the requirement's order"
git switch -q -c feat/REQ-0001-page

# Ledger: said, design
./loom add REQ-0001 said text="it has to be understandable" by=quantuzo >/dev/null || fail "can't record said"
printf 'Every judgment card is self-contained.\nRender the basis as Markdown.\n' | LOOM_ORDER=$token ./loom write REQ-0001 design >/dev/null || fail "./loom write can't write the design section"
git grep -q "it has to be understandable" refs/loom/ledger || fail "the said entry didn't go into the ledger"
git grep -q "the basis as Markdown" refs/loom/ledger || fail "the design didn't go into the ledger"

# Work record: thoughts, changes
LOOM_ORDER=$token ./loom add REQ-0001 thought text="render with marked, no framework" >/dev/null || fail "can't record a thought"
LOOM_ORDER=$token ./loom add REQ-0001 change text="the basis switched from pre to rendered HTML" >/dev/null || fail "can't record a change"
git grep -q "render with marked" refs/loom/ledger && fail "the thought went into the ledger"
git grep -q "the basis switched from pre to" refs/loom/ledger && fail "the change went into the ledger"
[ -n "$(git status --porcelain)" ] || fail "no work record changes in the workspace"
w=$(grep -rl --exclude-dir=.git --exclude-dir=.ledger --exclude-dir=scenarios "render with marked" .) || fail "can't find the work record containing the thought in the workspace"
[ "$(echo "$w" | wc -l)" = 1 ] && grep -q "the basis switched from pre to" $w || fail "one requirement's work record is more than one file: $w"
./loom show REQ-0001 | grep -q "render with marked" || fail "./loom show can't see the work record on this branch"

# The work record travels with the branch
git add -A && git commit -q -m "[REQ-0001] work record" || fail "can't commit"
git switch -q main
grep -rq --exclude-dir=.git --exclude-dir=.ledger --exclude-dir=scenarios "render with marked" . && fail "this thought is visible on main too"
./loom show REQ-0001 | grep -q "the basis as Markdown" || fail "the design in the ledger isn't visible on main"
exit 0
