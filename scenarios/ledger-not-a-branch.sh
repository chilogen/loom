# Scenario: the ledger isn't a branch: it's not in the branch list, has no checked-out worktree, and is written only by ./loom; when two machines claim the same requirement at once, the later one re-runs on the latest ledger and the claim fails; the ledger's history is a straight line
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"

git show-ref --verify -q refs/loom/ledger || fail "the ledger isn't at refs/loom/ledger"
git for-each-ref --format='%(refname)' refs/heads | grep -qv '^refs/heads/main$' && fail "the branch list has something besides main: $(git branch -a)"
[ "$(git worktree list | wc -l)" = 1 ] || fail "the ledger has a checked-out worktree: $(git worktree list)"
[ -e .ledger/.git ] && fail ".ledger is a git worktree, not a snapshot"

# Two machines sharing one remote; the ledger is pushed to the remote
remote="$GAME.remote.git" && git init -q --bare "$remote"
sed -i 's/^push = false/push = true/' loom.toml && git commit -q -am "push the ledger to the remote" || fail "can't turn on ledger pushing"
git remote add origin "$remote" && git push -q origin main --tags || fail "can't push to the remote"
./loom ledger sync >/dev/null || fail "the ledger can't be pushed to the remote"
git --git-dir="$remote" show-ref --verify -q refs/loom/ledger || fail "the remote has no ledger"
a=$PWD && b="$GAME.second" && git clone -q "$remote" "$b"
(cd "$b" && XDG_CACHE_HOME="$GAME.machine2" ./loom setup >/dev/null) || fail "setup failed on the second machine"
(cd "$b" && XDG_CACHE_HOME="$GAME.machine2" ./loom show REQ-0001 | grep -q "status: wanted") || fail "the second machine can't see the ledger after cloning"

# Both see wanted; A claims first and pushes, B claims without pulling again: push rejected, re-run on the latest ledger, claim fails
./loom claim REQ-0001 --as alice >/dev/null || fail "the first machine can't claim"
out=$(cd "$b" && XDG_CACHE_HOME="$GAME.machine2" ./loom claim REQ-0001 --as bob 2>&1) && fail "both machines claimed successfully: $out"
(cd "$b" && XDG_CACHE_HOME="$GAME.machine2" ./loom show REQ-0001 | grep -q "alice") || fail "after re-running, the second machine doesn't see alice's claim"
[ -z "$(git --git-dir="$remote" log --merges --format=%h refs/loom/ledger)" ] || fail "the ledger's history has merge commits"
git --git-dir="$remote" log --format=%s refs/loom/ledger | grep -q "manual edit" && fail "the ledger has \"manual edit\" commits"
exit 0
