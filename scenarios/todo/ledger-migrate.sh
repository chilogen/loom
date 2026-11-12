# Scenario: an old-style ledger (ledger branch, .ledger/ worktree, leftover refs/original) is migrated once: replayed under the new rules, keeping only what the ledger should record, "manual edits" folded into the next write, with the author, time and provenance of judgments intact; work records move to the requirement's branch; the old branch, worktree and refs/original are gone; zero-padding is dropped from IDs, leaving one form in the ledger, main commit titles and in-progress branch names; ledger commit messages are rewritten in English and identifiers
# Checks: design/two-histories.md "What follows"
# Approved: quantuzo (including later additions: Loom-Id and Loom-Event added to old commits; zero-padding dropped from IDs)
. "$LOOM/scenarios/lib"
framework
# Build an old-style ledger: use git directly to create the kind of history the current engine writes
empty=$(git hash-object -t tree -w /dev/null) && git branch ledger "$(git commit-tree "$empty" -m "loom: initialize the shared ledger")" &&
  rm -rf .ledger && git worktree add -q .ledger ledger || fail "(the scenario itself is set up wrong: the old-style ledger can't be built)"
req=.ledger/requirements/4-REQ-0001-page.md && mkdir -p .ledger/requirements
commit() { git -C .ledger add -A && GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git -C .ledger commit -q -m "$2" -m "$3"; }
cp project/extensions/loom-dev/templates/requirement.md "$req"
python3 - "$req" <<'PY'
import sys, re
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
for k, v in (("id", "REQ-0001"), ("title", "readable page"), ("from", "[]"), ("date", "2026-11-01")):
    s = s.replace("{{" + k + "}}", v)
s = re.sub(r"\{\{[^}]*\}\}", "", s)
open(p, "w", encoding="utf-8").write(s)
PY
grep -q "^id: REQ-0001" "$req" || fail "(the scenario itself is set up wrong: the template's header isn't as expected)"
commit "2026-11-01T10:00:00" "[loom] new requirement readable page (alice)" "Loom-Harness: claude"
sed -i 's/<!-- @want -->/<!-- @want -->\nnow the basis is the raw text in pre./' "$req"
commit "2026-11-01T10:05:00" "[loom] manual edit (alice)" "Loom-Harness: unknown"
sed -i 's/<!-- @thoughts -->/<!-- @thoughts -->\n- 2026-11-01 developer: render with marked/' "$req"
commit "2026-11-01T10:06:00" "[loom] REQ-0001 add thought (alice)" "Loom-Harness: claude"
sed -i 's/^status: wanted/status: design/; s/^design_by:.*/design_by: quantuzo/' "$req"
commit "2026-11-01T11:00:00" "[loom] REQ-0001 design_by=quantuzo (on behalf of quantuzo) (alice)" "Loom-Harness: claude
Loom-Gate-By: quantuzo
Loom-Source: by-proxy"
sed -i 's/<!-- @changes -->/<!-- @changes -->\n- the basis became rendered HTML/' "$req"
commit "2026-11-01T12:00:00" "[loom] REQ-0001 add change (alice)" "Loom-Harness: claude"
git update-ref refs/original/refs/heads/ledger ledger~1
git switch -q -c feat/REQ-0001-page && git switch -q main
git commit -q --allow-empty -m "[REQ-0001] readable page" || fail "(the scenario itself is set up wrong: the commit on main can't be created)"

./loom ledger migrate >/dev/null || fail "./loom ledger migrate failed"

# The ledger moved to refs/loom/ledger, and the old ones are all gone
git show-ref --verify -q refs/loom/ledger || fail "no refs/loom/ledger after the migration"
git show-ref --verify -q refs/heads/ledger && fail "the old ledger branch is still there"
[ -z "$(git for-each-ref refs/original)" ] || fail "refs/original is still there"
[ -e .ledger/.git ] && fail ".ledger is still a git worktree"
[ "$(git worktree list | wc -l)" = 1 ] || fail "the ledger's worktree is still there: $(git worktree list)"

# History: replayed under the new rules
subjects=$(git log --format=%s refs/loom/ledger)
echo "$subjects" | grep -q "manual edit" && fail "the replayed ledger still has \"manual edit\": $subjects"
echo "$subjects" | grep -Eq "add (thought|change)" && fail "commits that only changed work records remain in the ledger: $subjects"
[ -z "$(git log --merges --format=%h refs/loom/ledger)" ] || fail "the replayed ledger has merge commits"
git show refs/loom/ledger:requirements/ >/dev/null 2>&1 || fail "the ledger has no requirements/"
git grep -q "now the basis is the raw text in pre" refs/loom/ledger || fail "the content written by the \"manual edit\" was lost"
gate=$(git log --format=%H --grep="^Loom-Event: gate" refs/loom/ledger | head -1)
[ -n "$gate" ] || fail "the write that confirmed the design is gone: $subjects"
[ "$(git log -1 --format=%an "$gate")" = "$(git config user.name)" ] || fail "the judgment's author changed: $(git log -1 --format=%an "$gate")"
[ "$(git log -1 --format=%ad --date=format:%Y-%m-%dT%H:%M "$gate")" = "2026-11-01T11:00" ] || fail "the judgment's time changed: $(git log -1 --format=%ad "$gate")"
git log -1 --format=%B "$gate" | grep -q "^Loom-Source: by-proxy$" || fail "the judgment's provenance was lost or wasn't rewritten in English: $(git log -1 --format=%B "$gate")"
git log --format=%B refs/loom/ledger | python3 -c 'import sys,re; sys.exit(0 if re.search(r"[一-鿿]", sys.stdin.read()) else 1)' && fail "after replay the ledger's commit messages still have Chinese characters: $(git log --format=%s refs/loom/ledger)"
git log -1 --format=%B "$gate" | grep -q "Loom-Id: REQ-1$" && git log -1 --format=%B "$gate" | grep -q "Loom-Event: gate" ||
  fail "during replay, old commits didn't get Loom-Id and Loom-Event added: $(git log -1 --format=%B "$gate")"

# Work record: moved to the requirement's branch, not in the ledger
git grep -q "render with marked" refs/loom/ledger && fail "the thought is still in the ledger"
git grep -q "the basis became rendered HTML" refs/loom/ledger && fail "the change is still in the ledger"
git grep -q "render with marked" feat/REQ-1-page || fail "the thought wasn't moved to the requirement's branch"
git grep -q "the basis became rendered HTML" feat/REQ-1-page || fail "the change wasn't moved to the requirement's branch"

# Drop zero-padding from IDs: only one form remains in the ledger, main and branch names
git grep -q "REQ-0001" refs/loom/ledger && fail "the ledger's content still has zero-padded IDs"
git ls-tree -r --name-only refs/loom/ledger | grep -q "REQ-1-" || fail "ledger file names weren't changed to the unpadded ID: $(git ls-tree -r --name-only refs/loom/ledger)"
git log --format=%B refs/loom/ledger | grep -q "REQ-0001" && fail "the ledger's commit messages still have zero-padded IDs"
git log --format=%s main | grep -q "^\[REQ-1\] readable page" || fail "main's commit title wasn't changed to the unpadded ID: $(git log --format=%s main)"
git log --format=%B main | grep -q "REQ-0001" && fail "main's commit messages still have zero-padded IDs"
git show-ref --verify -q refs/heads/feat/REQ-0001-page && fail "the in-progress branch is still called feat/REQ-0001-page"
./loom check >/dev/null || { ./loom check; fail "check fails after the migration"; }
exit 0
