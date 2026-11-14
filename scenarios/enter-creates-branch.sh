# Scenario: entering a requirement that nobody has worked on creates its own branch from main, named from its ID and slug, and switches to it; files written before entering come along; entering neither claims it nor changes its status; taking its order from elsewhere puts the workspace on that branch, nothing for the Agent to do; a requirement checked out in another worktree can't be entered here
# Checks: REQ-27 Design "One requirement, one branch, one workspace"; "Entering is a loom command"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
mkdir -p scenarios/todo && echo "# Scenario: a card is self-contained" > scenarios/todo/card.sh   # refining, written before entering

./loom enter REQ-1 >/dev/null || fail "can't enter a requirement"
[ "$(git branch --show-current)" = "REQ-1-readable-page" ] || fail "entering didn't switch to the requirement's branch: $(git branch --show-current)"
[ "$(git rev-parse HEAD)" = "$(git rev-parse main)" ] || fail "the new branch didn't start from main"
[ -f scenarios/todo/card.sh ] || fail "a file written before entering didn't come along"
./loom show REQ-1 | grep -q "status: wanted" || fail "entering changed the requirement's status"
./loom show REQ-1 | grep -Eq "^owner: *[^ ]" && fail "entering claimed the requirement: entering says where, claiming says who"

# Taking the order is all a developer does: it lands on the branch
git add -A && git commit -qm "card scenario"
git switch -q main
./loom order REQ-1 --as developer >/dev/null || fail "can't take the requirement's order"
[ "$(git branch --show-current)" = "REQ-1-readable-page" ] || fail "taking the order didn't put the workspace on the requirement's branch: $(git branch --show-current)"

# One requirement, one workspace
git switch -q main
git worktree add -q "$GAME.elsewhere" REQ-1-readable-page || fail "couldn't set up a second worktree"
out=$(./loom enter REQ-1 2>&1) && fail "entered a requirement whose branch is checked out in another worktree"
echo "$out" | grep -q "$GAME.elsewhere" || fail "the refusal doesn't say where the requirement is checked out: $out"
[ "$(git branch --show-current)" = "main" ] || fail "the refused enter moved this workspace"
exit 0
