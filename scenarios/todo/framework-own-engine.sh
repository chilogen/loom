# Scenario: the framework repository is itself a Loom project: its lock says "use this repository's latest version"; if the engine in the workspace breaks, ./loom answers as usual; the new one is used only after a new version is cut
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses", design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
# A copy of the framework repository: lock says "use the latest version" (source "." = this repository itself), the first commit tagged v0.1.0
framework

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

# Workspace changes aren't used until a new version is cut; they're used after
echo "# a new version" >> loomkit/__init__.py && git commit -q -am "change engine"
./loom version | grep -q "0.1.0" || fail "no new version was cut, yet ./loom ran the workspace's new version"
verify true
./loom upgrade >/dev/null || fail "cutting a new version didn't succeed"
./loom version | grep -q "0.1.1" || fail "after cutting a new version, it isn't the new one in use"
exit 0
