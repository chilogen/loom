# Scenario: the framework repository is itself a Loom project: its lock points to one of its own commits; if the engine in the workspace breaks, ./loom answers as usual; the new one is used only after the lock is changed
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses"
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
# A copy of the framework repository: the workspace source committed into a repository, with the lock pointing to that commit (source "." = this repository itself)
fw="$GAME.framework" && mkdir "$fw"
(cd "$LOOM" && git ls-files -co --exclude-standard -z | xargs -0 cp --parents -t "$fw")
cd "$fw" && git init -q -b main && git add -A && git commit -q -m "framework" || fail "the copy of the framework repository couldn't be set up"
c1=$(git rev-parse HEAD)
echo ". $c1" > loom.lock && git commit -q -am "lock to one of its own commits"
export XDG_CACHE_HOME="$GAME.machine"
./loom setup >/dev/null || fail "./loom setup didn't succeed in the framework repository"

# It's a project using a different practice
./loom check >/dev/null || { ./loom check; fail "check fails for the framework repository as a project"; }
./loom sync --check >/dev/null || fail "the framework repository's AGENTS.md and rules pack aren't the latest output of ./loom sync"
[ -e .loom ] && fail "the framework repository has a copy of the engine"
[ -e requirements ] || [ -e sessions ] || [ -e .jitr/units ] && fail "the hand-maintained requirements/, sessions/ and .jitr/units/ are still there"
./loom new thread "parry" >/dev/null 2>&1 && fail "the game-making practice is enabled in the framework repository"
./loom new requirement "readable page" | grep -q "REQ-0001" || fail "can't create requirements in the framework repository"

# Break the engine in the workspace: the development flow is unaffected
echo 'raise SystemExit("engine broken")' >> loomkit/__init__.py
python3 loom.py --root . next >/dev/null 2>&1 && fail "(the scenario itself is set up wrong: the workspace's engine isn't really broken)"
./loom next | grep -q "REQ-0001" || fail "the workspace's engine is broken, and ./loom broke with it"
./loom add REQ-0001 said text="it has to be understandable" >/dev/null || fail "the workspace's engine is broken and posting fails"
git checkout -q loomkit/__init__.py

# Workspace changes aren't used until the lock is changed; they're used after
echo "9.9.9" > VERSION && git commit -q -am "new version"
c2=$(git rev-parse HEAD)
./loom version | grep -q "9.9.9" && fail "the lock wasn't changed, yet ./loom ran the workspace's new version"
./loom upgrade --ref "$c2" >/dev/null || fail "changing the lock didn't succeed"
grep -q "^\. $c2$" loom.lock || fail "after changing the lock it doesn't point to the new commit"
./loom version | grep -q "9.9.9" || fail "after changing the lock, it isn't the new version in use"
exit 0
