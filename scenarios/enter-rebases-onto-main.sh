# Scenario: entering a requirement whose branch exists brings it up to date by rebasing it onto main: main's new work is underneath, the branch's own commits are kept, and the branch stays a straight line; with uncommitted changes it refuses and leaves everything as it was
# Checks: REQ-27 Design "Entering is a loom command" (rebase onto main; needs a clean workspace)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
./loom enter REQ-1 >/dev/null || fail "can't enter a requirement"
echo "card" > card.txt && git add card.txt && git commit -qm "card on the branch"
git switch -q main && echo "lock" > lock.txt && git add lock.txt && git commit -qm "main moved on"   # someone else's work lands on main

./loom enter REQ-1 >/dev/null || fail "can't enter the requirement again after main moved on"
[ "$(git branch --show-current)" = "REQ-1-readable-page" ] || fail "entering again didn't switch to the requirement's branch"
git merge-base --is-ancestor main HEAD || fail "entering didn't bring main's new work into the branch"
[ "$(git log --format=%s main..HEAD)" = "card on the branch" ] || fail "the branch's own commits weren't kept as they were: $(git log --format=%s main..HEAD)"
[ -z "$(git log --merges --format=%h main..HEAD)" ] || fail "the branch isn't a straight line on top of main (merge commits)"

# A dirty workspace: refused, nothing moves
git switch -q main && echo "lock 2" > lock.txt && git commit -qam "main again"
echo "half-done" >> lock.txt
before=$(git rev-parse REQ-1-readable-page)
./loom enter REQ-1 >/dev/null 2>&1 && fail "entered with uncommitted changes in the workspace"
[ "$(git branch --show-current)" = "main" ] || fail "the refused enter moved this workspace"
[ "$(git rev-parse REQ-1-readable-page)" = "$before" ] || fail "the refused enter changed the branch"
grep -q "half-done" lock.txt || fail "the refused enter lost the uncommitted change"
exit 0
