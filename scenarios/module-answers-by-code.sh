# Scenario: a project extension answers what needs computing with its own code — computed to-dos, entry conditions, creation conditions, what the next handler needs to see, checks — written the same way as core
# Checks: design/engine-words.md "core has no private channel"
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
m=project/extensions/chores
mkdir -p $m/templates $m/tools
cat > $m/module.toml <<'T'
name = "chores"
version = "0.0.1"
summary = "chores: big ones split into small ones, and a big one is done only when the small ones are"
requires = ["core"]

[[kinds]]
name = "chore"
prefix = "CHORE"
dir = "pipeline/chores"
template = "templates/chore.md"
loop = "production"
statuses = ["open", "doing", "done"]
terminal = ["done"]
claim = { from = "open", to = "doing" }

[[hooks]]
on = "next"
run = "{python} {module}/tools/chores.py next"
description = "chores not split up that can be done directly"

[[hooks]]
on = "chore:done"
run = "{python} {module}/tools/chores.py enter"
description = "the chores split off are all done"

[[hooks]]
on = "new:chore"
run = "{python} {module}/tools/chores.py new"
description = "a finished chore can't be split further"

[[hooks]]
on = "context"
run = "{python} {module}/tools/chores.py context"
description = "chores split off"

[[hooks]]
on = "check"
run = "{python} {module}/tools/chores.py check"
description = "splitting chores"
T
cat > $m/templates/chore.md <<'T'
---
id: {{id}}
title: {{title}}
status: open
owner:
from: {{from}}
created: {{date}}
updated: {{date}}
---
# {{title}}
T
cat > $m/tools/chores.py <<'T'
import json, os, sys
import loom

pl = loom.Pipeline(loom.project())
split = lambda d: [x for x in pl.of("chore") if d.id in x.lst("from")]      # chores split off from d
what = sys.argv[1]
if what == "next":
    print(json.dumps([{"who": "production", "title": "chores that can be done directly", "role": "implementer",
                       "items": [loom.row(d) for d in pl.of("chore", "open") if not split(d)]}], ensure_ascii=False))
elif what == "enter":
    undone = [x.id for x in split(pl.get(os.environ["LOOM_ID"])) if x.status != "done"]
    if undone:
        sys.exit(f"chores split off not done yet: {', '.join(undone)}")
elif what == "new":
    done = [f for f in os.environ.get("LOOM_FROM", "").split() if f in pl.docs and pl.docs[f].status == "done"]
    if done:
        sys.exit(f"{', '.join(done)} is already done; can't be split further")
elif what == "context":
    d = pl.get(os.environ["LOOM_ID"])
    if d.kind == "chore" and split(d):
        print("# Chores split off\n" + "\n".join(loom.fmt(x) for x in split(d)))
elif what == "check":
    for d in pl.of("chore", "done"):
        if any(x.status != "done" for x in split(d)):
            print(f"{d.id} is done, but what was split off isn't")
            sys.exit(1)
    print(f"WARN {len(pl.of('chore'))} chores in total")
T
./loom sync >/dev/null || fail "sync failed after adding the extension"

./loom new chore "move house" >/dev/null && ./loom new chore "pack up" --from CHORE-0001 >/dev/null || fail "can't create chores"
todo=$(./loom next production)
echo "$todo" | grep -q "can be done directly" || fail "the to-dos computed by the extension don't appear in next"
echo "$todo" | grep -q "CHORE-0002" || fail "the computed to-dos don't include the one that can be done directly"
echo "$todo" | grep -q "CHORE-0001" && fail "a chore already split is still listed among those that can be done directly"

./loom show CHORE-0001 | grep -q "split off" || fail "show doesn't include the content the extension gives the next handler"
./loom order CHORE-0001 --as implementer | grep -q "split off" || fail "the order's context doesn't include the content the extension gives the next handler"

./loom set CHORE-0001 status=done 2>&1 | grep -q "not done yet: CHORE-0002" || fail "the entry condition computed by the extension didn't block it"
./loom set CHORE-0002 status=done >/dev/null || fail "a chore with no split can't be done"
./loom set CHORE-0001 status=done >/dev/null || fail "everything split off is done, yet it still can't enter done"
./loom new chore "split another" --from CHORE-0001 2>&1 | grep -q "can't be split further" || fail "the creation condition computed by the extension didn't block it"

./loom check | grep -q "WARN.*2 chores in total" || fail "the warning the extension gives during check isn't listed"
LOOM_RUN=true ./loom run >/dev/null || fail "the driver can't run when there are to-dos computed by the extension"
exit 0
