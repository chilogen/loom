# Scenario: a new project has no copy of the engine, only a one-line lock naming a specific upstream version and its commit; each machine fetches by the lock once and can refetch if lost; another checkout uses the same version; a new upstream version doesn't change it, and upgrading is a one-line change to the lock; if upstream moves the version to another commit, fetching reports an error
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses", design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
t="$GAME.lock" && mkdir -p "$t"
# Upstream: the workspace source committed into a repository (scenarios accept the workspace source)
src="$t/upstream" && mkdir "$src"
(cd "$LOOM" && git ls-files -co --exclude-standard -z | xargs -0 cp --parents -t "$src")
rm -f "$src/VERSION"
git -C "$src" init -q -b main && git -C "$src" add -A && git -C "$src" commit -q -m "upstream" && git -C "$src" tag -a v0.1.0 -m "first version" || fail "the upstream repository couldn't be set up"
c1=$(git -C "$src" rev-parse HEAD)

# First machine: create a project
export XDG_CACHE_HOME="$t/machine1"          # each machine's fetched engines live under $XDG_CACHE_HOME/loom/
python3 "$src/loom.py" init "$t/proj" >/dev/null || fail "loom init didn't succeed"
cd "$t/proj"
[ -e .loom ] && fail "the project still has a copy of the engine in .loom/"
git ls-files | grep -Eq '(^|/)loomkit/|(^|/)loom\.py$' && fail "the engine's source went into the project's repository"
[ "$(wc -l < loom.lock)" = 1 ] || fail "the lock isn't one line"
grep -q "$src" loom.lock && grep -q "v0.1.0" loom.lock && grep -q "$c1" loom.lock || fail "the lock doesn't say where the engine comes from, which version and which commit: $(cat loom.lock)"
./loom version | grep -q "0.1.0" || fail "./loom version didn't say the version"
./loom check >/dev/null || { ./loom check; fail "the engine fetched by the lock can't run check"; }
./loom version | grep -q "$c1" || fail "./loom version didn't say which commit is in use"

# Second machine: checks out the same repository, nothing installed
git clone -q "$t/proj" "$t/proj2" && cd "$t/proj2"
export XDG_CACHE_HOME="$t/machine2"
./loom version | grep -q "$c1" || fail "another checkout isn't using the same engine version"
[ "$(ls "$XDG_CACHE_HOME/loom" | wc -l)" = 1 ] || fail "the same commit has more than one copy on one machine"
rm -rf "$XDG_CACHE_HOME" && ./loom version | grep -q "$c1" || fail "the fetched engine wasn't refetched after being deleted"

# Upgrade: upstream has a new commit, the project changes its lock
echo "# a new version" >> "$src/loomkit/__init__.py" && git -C "$src" commit -q -am "new version" && git -C "$src" tag -a v0.2.0 -m "new version"
c2=$(git -C "$src" rev-parse HEAD)
cd "$t/proj" && export XDG_CACHE_HOME="$t/machine1"
./loom version | grep -q "0.2.0" && fail "the lock wasn't changed, yet upstream's new version is in use"
./loom upgrade >/dev/null || fail "the upgrade didn't succeed"
grep -q "v0.2.0" loom.lock && grep -q "$c2" loom.lock && [ "$(wc -l < loom.lock)" = 1 ] || fail "after the upgrade the lock doesn't point to the new version and its commit: $(cat loom.lock)"
[ "$(git diff --numstat -- loom.lock | cut -f1,2)" = "1	1" ] || fail "the upgrade isn't a one-line change to the lock in the project"
./loom version | grep -q "0.2.0" || fail "after changing the lock, it isn't the new version in use"
(cd "$t/proj2" && XDG_CACHE_HOME="$t/machine2" ./loom version | grep -q "0.2.0") && fail "the checkout whose lock wasn't changed changed too"

# Upstream moved v0.2.0 to another commit: a new machine fetching it gets an error instead of silently switching engines
git -C "$src" tag -f -a v0.2.0 -m "moved" "$c1" >/dev/null
out=$(XDG_CACHE_HOME="$t/machine4" ./loom version 2>&1) && fail "upstream moved the version, yet a new machine fetched the engine as usual"
echo "$out" | grep -q "v0.2.0" || fail "when the version doesn't match, it doesn't say which version: $out"
git -C "$src" tag -f -a v0.2.0 -m "moved back" "$c2" >/dev/null

# Source gone: machines that fetched it work as usual; a new machine says clearly it can't fetch
mv "$src" "$src.gone"
./loom check >/dev/null || fail "the source is gone, and even a machine that already fetched the engine can't run"
out=$(XDG_CACHE_HOME="$t/machine3" ./loom version 2>&1) && fail "the source is gone, yet a new machine fetched the engine"
echo "$out" | grep -q "$src" || fail "when the engine can't be fetched, it doesn't say where from"
exit 0
