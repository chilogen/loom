# Scenario: IDs aren't zero-padded: a new requirement is called REQ-1, likewise in ledger file names and commit messages; the padded form REQ-0001 isn't accepted, with no compatibility kept
# Checks: design/two-histories.md "What follows" (IDs not zero-padded)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
out=$(./loom new requirement "readable page") || fail "can't create a requirement"
echo "$out" | grep -qw "REQ-1" || fail "the new requirement isn't REQ-1: $out"
echo "$out" | grep -q "REQ-0001" && fail "new requirements are still zero-padded: $out"
./loom new requirement "opens offline" >/dev/null && ./loom show REQ-2 | grep -q "^id: REQ-2$" || fail "the second requirement isn't REQ-2"
./loom show REQ-1 | grep -q "^id: REQ-1$" || fail "./loom show REQ-1 can't see it"
git ls-tree -r --name-only refs/loom/ledger | grep -Eq "REQ-1(-|\.md$)" || fail "ledger file names don't use the unpadded ID: $(git ls-tree -r --name-only refs/loom/ledger)"

# The zero-padded form isn't accepted: no compatibility kept
./loom show REQ-0001 >/dev/null 2>&1 && fail "the padded form REQ-0001 is still accepted: no compatibility should be kept"
git log --format=%B refs/loom/ledger | grep -q "REQ-0" && fail "the ledger's commit messages have zero-padded forms"
git grep -q "REQ-0" refs/loom/ledger && fail "the ledger's content has zero-padded forms"
exit 0
