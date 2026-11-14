# Scenario: done is run from the requirement's own branch: from another requirement's branch it is refused with "./loom enter" and nothing lands; from its own branch it lands only that branch and leaves the others alone; a requirement that no longer lands cleanly is refused with "./loom enter", not a git command
# Checks: REQ-27 Design "`done` is run from the requirement's own branch"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
verify true
ready() {      # ready <ID> <title>: both gates passed, building
  ./loom new requirement "$2" >/dev/null && echo "a design" | ./loom write "$1" design >/dev/null &&
    echo "- scenarios/todo/x.sh" | ./loom write "$1" scenarios >/dev/null &&
    LOOM_GATE_BY=quantuzo ./loom set "$1" design_by=quantuzo scenarios_by=quantuzo status=building >/dev/null || fail "$1 couldn't get to building"
}
ready REQ-1 "readable page"
ready REQ-2 "lock by tag"
./loom enter REQ-1 >/dev/null && echo one > one.txt && git add one.txt && git commit -qm "page work" || fail "can't work on REQ-1"
./loom enter REQ-2 >/dev/null || fail "can't enter REQ-2 from REQ-1's branch"
[ -e one.txt ] && fail "REQ-2's new branch started from REQ-1's branch, not from main"
echo two > two.txt && git add two.txt && git commit -qm "lock work"

# Standing on REQ-2's branch, REQ-1 can't be done: it would verify and record the wrong workspace
out=$(./loom set REQ-1 status=done 2>&1) && fail "REQ-1 was done from another requirement's branch"
echo "$out" | grep -q "loom enter REQ-1" || fail "the refusal doesn't say to run ./loom enter REQ-1 first: $out"
git log -1 --format=%s main | grep -q "^\[REQ-1\]" && fail "the refused done still landed REQ-1 on main"
./loom show REQ-1 | grep -q "status: building" || fail "the refused done changed REQ-1's status"

# From its own branch it lands, and only it
./loom enter REQ-1 >/dev/null || fail "can't enter REQ-1"
./loom set REQ-1 status=done >/dev/null || fail "REQ-1 can't be done from its own branch"
git log -1 --format=%s main | grep -q "^\[REQ-1\]" || fail "main's last commit isn't REQ-1's"
git cat-file -e main:one.txt || fail "REQ-1's work isn't on main"
git cat-file -e main:two.txt 2>/dev/null && fail "REQ-2's work landed on main with REQ-1"
git rev-parse -q --verify refs/heads/REQ-1-readable-page >/dev/null && fail "REQ-1's branch is still there after done"
git rev-parse -q --verify refs/heads/REQ-2-lock-by-tag >/dev/null || fail "another requirement's branch was touched"

# main moves on in a way REQ-2 no longer lands on cleanly
git switch -q main && echo "main's two" > two.txt && git add two.txt && git commit -qm "two on main"
git switch -q REQ-2-lock-by-tag
out=$(./loom set REQ-2 status=done 2>&1) && fail "REQ-2 was done although it no longer lands on main cleanly"
echo "$out" | grep -q "loom enter REQ-2" || fail "the refusal doesn't say to run ./loom enter REQ-2: $out"
echo "$out" | grep -q "git merge" && fail "the refusal tells the Agent to run git itself: $out"
./loom show REQ-2 | grep -q "status: building" || fail "the refused done changed REQ-2's status"
exit 0
