# Scenario: a deliverable with unresolved entries can't enter a finished status; resolving them, or writing their destination (another deliverable), allows it. Same for every practice, checked by the engine
# Checks: design/project.md "Rules that hold on both sides exist only once" (done only with no loose ends)
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
m=project/extensions/chores
mkdir -p $m/templates
cat > $m/module.toml <<'T'
name = "chores"
version = "0.0.1"
summary = "chores: doing them turns up things left undone or undecided"

[[kinds]]
name = "chore"
prefix = "CHORE"
dir = "pipeline/chores"
template = "templates/chore.md"
loop = "production"
statuses = ["open", "done", "dropped"]
terminal = ["done", "dropped"]

[[entries]]
kind = "chore"
name = "left"
label = "Left undone"
anchor = "left"
prefix = "L"
line = "- [ ] {id} {text}"
routed = true
T
printf -- '---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n\n## Left undone <!-- @left -->\n' > $m/templates/chore.md
./loom sync >/dev/null || fail "sync failed after adding the extension"

./loom new chore "move house" >/dev/null && ./loom new chore "end the lease" >/dev/null || fail "can't create chores"
./loom add CHORE-0001 left text="old sofa not dealt with" >/dev/null && ./loom add CHORE-0001 left text="keys not returned yet" >/dev/null || fail "can't record left undone"

out=$(./loom set CHORE-0001 status=done 2>&1) && fail "there are still unresolved entries, yet the chore is done"
echo "$out" | grep -q "L-1" && echo "$out" | grep -q "L-2" || fail "when refused, it doesn't point out which entries are unresolved"
./loom resolve CHORE-0001#L-1 >/dev/null || fail "can't resolve the entry"
./loom set CHORE-0001 status=done 2>&1 | grep -q "L-2" || fail "one entry is still unresolved, yet the chore is done"
./loom resolve CHORE-0001#L-2 "CHORE-0002" >/dev/null || fail "can't write the destination"
./loom set CHORE-0001 status=done >/dev/null || fail "all entries are resolved or have destinations, yet the chore still can't be done"
find .ledger/pipeline/chores -maxdepth 1 -name '5-CHORE-0001*.md' | grep -q . || fail "the finished deliverable didn't sort into tier 5"

# Dropping is also an ending: loose ends can't be left either
./loom add CHORE-0002 left text="deposit not refunded" >/dev/null
./loom set CHORE-0002 status=dropped 2>&1 | grep -q "L-1" || fail "the chore was dropped with unresolved entries"
./loom resolve CHORE-0002#L-1 >/dev/null || fail "can't resolve the entry before dropping"
./loom set CHORE-0002 status=dropped >/dev/null || fail "the chore still can't be dropped after its loose ends are resolved"
find .ledger/pipeline/chores -maxdepth 1 -name '6-CHORE-0002*.md' | grep -q . || fail "the dropped deliverable didn't sort into tier 6"
./loom check >/dev/null || { ./loom check; fail "check fails"; }
exit 0
