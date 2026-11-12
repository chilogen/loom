# Scenario: humans can still browse the ledger in .ledger/: it's a read-only snapshot, not in git, stating which commit it was exported from; edits are not posted and the next ./loom overwrites them; when the ledger changes only changed files are rewritten; if deleted it can be re-exported by hand
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null && ./loom new requirement "opens offline" >/dev/null || fail "can't create requirements"

f=$(find .ledger -name '*REQ-0001*.md' | head -1)
[ -n "$f" ] || fail "REQ-0001 not found in the snapshot: $(find .ledger | head)"
[ -w "$f" ] && fail "files in the snapshot aren't read-only"
[ -n "$(git status --porcelain --ignored=no -- .ledger)" ] && fail "the snapshot is visible to git: $(git status --porcelain)"
grep -rq "$(git rev-parse --short refs/loom/ledger)" .ledger/README* || fail "the snapshot doesn't state which ledger commit it was exported from"

# Snapshot edited: not posted; ./loom doesn't read it, and the next run overwrites it
before=$(git rev-parse refs/loom/ledger)
chmod u+w "$f" && sed -i 's/^status: wanted/status: done/' "$f"
./loom show REQ-0001 | grep -q "status: wanted" || fail "the snapshot was edited and ./loom read the edit"
[ "$(git rev-parse refs/loom/ledger)" = "$before" ] || fail "editing the snapshot added commits to the ledger"
grep -q "^status: wanted" "$f" || fail "the next ./loom run didn't overwrite the edited snapshot"

# Ledger changed: only changed files are rewritten
g=$(find .ledger -name '*REQ-0002*.md' | head -1)
t1=$(stat -c %Y "$f") && sleep 1.1
./loom add REQ-0002 said text="must be viewable offline" by=quantuzo >/dev/null || fail "can't record said"
grep -q "must be viewable offline" "$(find .ledger -name '*REQ-0002*.md' | head -1)" || fail "the ledger changed, but the snapshot didn't follow"
[ "$(stat -c %Y "$f")" = "$t1" ] || fail "unchanged files were rewritten too"

# Snapshot deleted: re-export by hand
rm -rf .ledger && ./loom ledger snapshot >/dev/null || fail "./loom ledger snapshot failed"
find .ledger -name '*REQ-0001*.md' | grep -q . || fail "REQ-0001 isn't in the snapshot after re-exporting"
exit 0
