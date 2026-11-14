# Scenario: when a requirement is dropped, its branch leaves the everyday view (git branch, git tag) but its work is kept under refs/loom/archive/
# Checks: REQ-27 Design "A dropped requirement's branch is kept out of sight"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
./loom enter REQ-1 >/dev/null && echo x > x.txt && git add x.txt && git commit -qm "explored" || fail "can't work on REQ-1"
tip=$(git rev-parse HEAD)
git switch -q main
LOOM_GATE_BY=quantuzo ./loom set REQ-1 status=dropped >/dev/null || fail "a human can't drop the requirement"
git branch --list 'REQ-1-*' | grep -q . && fail "the dropped requirement's branch is still in git branch"
git tag | grep -q "REQ-1" && fail "the archive shows up in git tag"
[ "$(git rev-parse -q --verify refs/loom/archive/REQ-1-readable-page)" = "$tip" ] || fail "the dropped requirement's work wasn't kept under refs/loom/archive/"
git log --format=%s refs/loom/archive/REQ-1-readable-page | grep -q "explored" || fail "the archive lost the branch's commits"
exit 0
