# Scenario: two machines each write the ledger several times offline, once racing for the same claim; after sync the remote is still a straight line, the different requirements done on each side are all there with authors and times unchanged, and the losing claim is not posted and the person is told
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
sed -i 's/^push = false/push = true/' loom.toml && git commit -q -am "push the ledger to the remote" || fail "can't turn on ledger pushing"
for t in readable-page opens-offline the-contested-one; do ./loom new requirement "$t" >/dev/null || fail "can't create a requirement"; done
remote="$GAME.remote.git" && git init -q --bare "$remote" && git remote add origin "$remote" && git push -q origin main --tags
./loom ledger sync >/dev/null || fail "the ledger can't be pushed to the remote"
a=$PWD && b="$GAME.second" && git clone -q "$remote" "$b"
B() { (cd "$b" && XDG_CACHE_HOME="$GAME.machine2" ./loom "$@"); }
B setup >/dev/null || fail "setup failed on the second machine"
base=$(git --git-dir="$remote" rev-parse refs/loom/ledger)

# Both offline: change the remote to an unreachable address
git remote set-url origin "$GAME.nowhere" && (cd "$b" && git remote set-url origin "$GAME.nowhere")
./loom claim REQ-0001 --as alice >/dev/null || fail "A can't claim offline"
./loom add REQ-0001 said text="recorded by A while offline" by=quantuzo >/dev/null || fail "A can't write offline"
./loom claim REQ-0003 --as alice >/dev/null || fail "A can't race for REQ-0003 offline"
B claim REQ-0002 --as bob >/dev/null || fail "B can't claim offline"
when=$(cd "$b" && git log -1 --format=%ad --date=iso-strict refs/loom/ledger)
B claim REQ-0003 --as bob >/dev/null || fail "B can't race for REQ-0003 offline"
git log -1 --format=%B refs/loom/ledger | grep -q "^Loom-Command: " || fail "the ledger commit didn't record the command that produced it: $(git log -1 --format=%B refs/loom/ledger)"

# Network restored: A syncs first, B second
git remote set-url origin "$remote" && (cd "$b" && git remote set-url origin "$remote")
./loom ledger sync >/dev/null || fail "A failed to sync"
out=$(B ledger sync 2>&1)
echo "$out" | grep -q "REQ-0003" || fail "B wasn't told about the claim it lost: $out"
[ -z "$(git --git-dir="$remote" log --merges --format=%h refs/loom/ledger)" ] || fail "the remote ledger has merge commits"
[ "$(git --git-dir="$remote" rev-list --first-parent --count "$base"..refs/loom/ledger)" = "$(git --git-dir="$remote" rev-list --count "$base"..refs/loom/ledger)" ] || fail "the remote ledger isn't a straight line"
B show REQ-0001 | grep -q "alice" && B show REQ-0002 | grep -q "bob" || fail "the different requirements done on each side weren't both kept"
B show REQ-0001 | grep -q "recorded by A while offline" || fail "the said entry A recorded offline was lost"
B show REQ-0003 | grep -q "alice" && ! B show REQ-0003 | grep -q "owner: bob" || fail "racing for the same claim, both sides counted"
git --git-dir="$remote" log --format=%ad --date=iso-strict --grep="REQ-0002" refs/loom/ledger | grep -qxF "$when" || fail "after re-running, the time of B's write changed"
exit 0
