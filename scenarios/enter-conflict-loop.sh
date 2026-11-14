# Scenario: when bringing a requirement's branch up to date conflicts, enter stops, names the conflicted files and says to run it again; the Agent only edits files and runs the same command, and loom carries the rebase through; --abort returns to where it was before entering
# Checks: REQ-27 Design "Entering is a loom command" (loom runs every git step; the Agent only edits files)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
echo "base" > notes.txt && git add notes.txt && git commit -qm "notes"
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
./loom enter REQ-1 >/dev/null || fail "can't enter a requirement"
echo "branch" > notes.txt && git commit -qam "branch side"
git switch -q main && echo "main" > notes.txt && git commit -qam "main side"

out=$(./loom enter REQ-1 2>&1) && fail "entering succeeded although the branch conflicts with main"
echo "$out" | grep -q "notes.txt" || fail "the stop doesn't name the conflicted file: $out"
echo "$out" | grep -q "loom enter REQ-1" || fail "the stop doesn't say to run the same command again: $out"
echo "both" > notes.txt                                  # the Agent's only part: resolve the file
./loom enter REQ-1 >/dev/null || fail "after the file was resolved, running enter again didn't finish"
[ "$(git branch --show-current)" = "REQ-1-readable-page" ] || fail "after finishing, it isn't on the requirement's branch"
[ -e "$(git rev-parse --git-path rebase-merge)" ] && fail "a rebase was left in progress"
git merge-base --is-ancestor main HEAD || fail "the branch doesn't sit on main after finishing"
[ "$(cat notes.txt)" = "both" ] || fail "the resolution wasn't kept"
git log --format=%s main..HEAD | grep -q "branch side" || fail "the branch's own commit was lost"

# Giving up: back to where it was
git switch -q main && echo "main again" > notes.txt && git commit -qam "main again"
before=$(git rev-parse REQ-1-readable-page)
./loom enter REQ-1 >/dev/null 2>&1 && fail "entering succeeded although the branch conflicts with main"
./loom enter REQ-1 --abort >/dev/null || fail "can't give up entering"
[ "$(git branch --show-current)" = "main" ] || fail "--abort didn't return to where it was before entering"
[ "$(git rev-parse REQ-1-readable-page)" = "$before" ] || fail "--abort left the branch changed"
[ -e "$(git rev-parse --git-path rebase-merge)" ] && fail "--abort left a rebase in progress"
exit 0
