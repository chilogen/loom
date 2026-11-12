# Scenario: the framework repository's lock says "use the latest version" once, with no VERSION file; upgrading means cutting an annotated tag on a commit where all scenarios pass and generated files were assembled by that version, with no extra commit on main; another machine uses it once it gets the tag; rolling back is also cutting a new tag
# Checks: design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
lock=$(cat loom.lock)
grep -Eq '[0-9a-f]{40}' loom.lock && fail "the framework repository's lock names a specific commit: $lock"
[ -e VERSION ] && fail "the repository still has a VERSION file"
./loom version | grep -q "0.1.0" || fail "./loom version didn't say it's using v0.1.0: $(./loom version)"
remote="$GAME.remote.git" && git init -q --bare "$remote" && git remote add origin "$remote" && git push -q origin main --tags
other="$GAME.second" && git clone -q "$remote" "$other"

# Engine changed: not used until a new version is cut
echo "# a new version" >> loomkit/__init__.py && git commit -q -am "change engine" || fail "can't commit"
./loom version | grep -q "0.1.0" || fail "without cutting a new version, ./loom picked up the workspace changes"

# Scenarios didn't all pass: don't cut
verify false
./loom upgrade 2>&1 | grep -q "scenario" || fail "the scenarios didn't all pass, and upgrade didn't say why"
[ "$(git tag | wc -l)" = 1 ] || fail "the scenarios didn't all pass, yet a new version was cut: $(git tag)"

# Generated files weren't assembled by this version: don't cut
verify true
echo "This version has one more sentence of introduction." >> project/extensions/loom-dev/AGENTS.base.md && git commit -q -am "changed the source of generated files without assembling"
./loom upgrade 2>&1 | grep -q "generated" || fail "the generated files weren't assembled by this version, and upgrade didn't say why"
[ "$(git tag | wc -l)" = 1 ] || fail "the generated files weren't assembled by this version, yet a new version was cut: $(git tag)"
git checkout -q HEAD~1 -- project/extensions/loom-dev/AGENTS.base.md && git commit -q -am "revert"

# Upgrade: cut a new annotated tag, no extra commit on main, the lock stays the same
head=$(git rev-parse HEAD)
./loom upgrade >/dev/null || fail "the scenarios pass and the generated files are up to date, yet the upgrade still fails"
[ "$(git rev-parse HEAD)" = "$head" ] || fail "the upgrade added commits on main: $(git log --oneline "$head"..HEAD)"
[ -z "$(git status --porcelain)" ] || fail "the workspace has changes after the upgrade: $(git status --porcelain)"
[ "$(cat loom.lock)" = "$lock" ] || fail "upgrading changed the lock"
[ "$(git cat-file -t v0.1.1)" = tag ] || fail "the new version v0.1.1 isn't an annotated tag: $(git tag)"
[ "$(git rev-parse v0.1.1^{commit})" = "$head" ] || fail "the new version wasn't cut on the current commit"
git cat-file -p v0.1.1 | grep -q "^tagger " && git cat-file -p v0.1.1 | grep -q "scenario" || fail "the tag doesn't record who, when and the basis: $(git cat-file -p v0.1.1)"
./loom version | grep -q "0.1.1" || fail "a new version was cut, but ./loom still isn't using it"

# Another machine: gets the tag and uses it
git push -q origin --tags || fail "the tag can't be pushed to the remote"
(cd "$other" && export XDG_CACHE_HOME="$GAME.machine2" && ./loom version | grep -q "0.1.0" && git fetch -q --tags &&
  ./loom version | grep -q "0.1.1") || fail "after another machine got the new tag, it isn't using the new version"

# Rollback: cut a new version pointing to an old commit
./loom upgrade --ref v0.1.0 >/dev/null || fail "can't roll back"
[ "$(git rev-parse v0.1.2^{commit})" = "$(git rev-parse v0.1.0^{commit})" ] || fail "rolling back didn't cut a new version pointing to the old commit: $(git tag)"
./loom version | grep -q "0.1.2" || fail "after rolling back, it isn't using v0.1.2"
exit 0
