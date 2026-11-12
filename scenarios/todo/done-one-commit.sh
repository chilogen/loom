# Scenario: when a requirement is done, its branch is squashed into one commit with the ID on main, containing the work record of the time and carrying pointers back to the ledger (the requirement, the ledger commit at that moment, every session that handled it), and the branch is deleted; the ledger records that commit on main; blame from any line of code reaches it in one step
# Checks: design/two-histories.md "When merging into main, the two histories point at each other"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
verify true
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
token=$(LOOM_SESSION=s-1 ./loom order REQ-0001 --as developer | jget token) || fail "can't take the requirement's order"
git switch -q -c feat/REQ-0001-page
echo "Every judgment card is self-contained." | LOOM_ORDER=$token LOOM_SESSION=s-1 ./loom write REQ-0001 design >/dev/null || fail "can't write the design"
echo "- scenarios/todo/page.sh" | LOOM_ORDER=$token LOOM_SESSION=s-1 ./loom write REQ-0001 scenarios >/dev/null || fail "can't write scenarios"
LOOM_ORDER=$token LOOM_GATE_BY=quantuzo ./loom set REQ-0001 design_by=quantuzo scenarios_by=quantuzo status=building >/dev/null || fail "can't go to building"

# Three commits on the branch, with a session change in between
for i in 1 2 3; do echo "line $i" >> page.txt && git add page.txt && git commit -q -m "commit $i during development"; done
LOOM_ORDER=$token LOOM_SESSION=s-2 ./loom add REQ-0001 thought text="render with marked" >/dev/null || fail "can't record a thought"
LOOM_ORDER=$token LOOM_SESSION=s-2 ./loom add REQ-0001 change text="added three lines to the page" >/dev/null || fail "can't record a change"
git add -A && git commit -q -m "work record" || fail "can't commit the work record"

base=$(git rev-parse main)
LOOM_ORDER=$token LOOM_SESSION=s-2 ./loom set REQ-0001 status=done >/dev/null || fail "the scenarios pass, but the requirement can't be done"
[ "$(git rev-list --count "$base"..main)" = 1 ] || fail "this requirement has more than one commit on main: $(git log --oneline "$base"..main)"
git log -1 --format=%s main | grep -q '^\[REQ-0001\]' || fail "the commit on main doesn't start with the requirement ID: $(git log -1 --format=%s main)"
trailer() { git log -1 --format="%(trailers:key=$1,valueonly,separator=%x2c)" main; }
[ "$(trailer Loom-Id)" = "REQ-0001" ] || fail "the commit doesn't point back to the requirement: $(git log -1 --format=%B main)"
led=$(trailer Loom-Ledger) && git merge-base --is-ancestor "$led" refs/loom/ledger || fail "Loom-Ledger isn't a commit in the ledger: $led"
git grep -q "Every judgment card is self-contained" "$led" || fail "the design of the time isn't visible in the ledger commit Loom-Ledger points to"
trailer Loom-Session | grep -q "s-1" && trailer Loom-Session | grep -q "s-2" || fail "the commit doesn't carry every session that handled it: $(trailer Loom-Session)"
git show main | grep -q "render with marked" || fail "the commit on main doesn't contain the work record of the time"
[ "$(git blame -s -l main -- page.txt | cut -d' ' -f1 | sort -u)" = "$(git rev-parse main)" ] || fail "blaming the three lines doesn't reach that commit on main in one step"

# Clean up: delete the branch; the ledger records the commit on main
[ "$(git for-each-ref --format='%(refname)' refs/heads)" = "refs/heads/main" ] || fail "other branches remain after done: $(git branch)"
./loom show REQ-0001 | grep -q "status: done" || fail "the requirement didn't enter done"
./loom show REQ-0001 | grep -q "$(git rev-parse --short=7 main)" || fail "the ledger didn't record that commit on main"

# Every pointer on main is in the ledger: ./loom check verifies, and forged ones get called out
./loom check >/dev/null || { ./loom check; fail "check fails after done"; }
echo "x" > fake.txt && git add fake.txt && git commit -q -m "[REQ-0001] forged" -m "Loom-Id: REQ-0001
Loom-Ledger: 0123456789abcdef0123456789abcdef01234567"
./loom check 2>&1 | grep -q "0123456789ab" || fail "main has a pointer outside the ledger, and check didn't say so"
exit 0
