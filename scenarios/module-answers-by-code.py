# Scenario: a project extension answers what needs computing with its own code — computed to-dos, entry conditions, creation conditions, what the next handler needs to see, checks — written the same way as core
# Checks: design/engine-words.md "core has no private channel"
from lib import *
import re

m = Path("project/extensions/chores")
(m / "templates").mkdir(parents=True)
(m / "tools").mkdir()
(m / "agents").mkdir()
write(m / "agents/implementer.md", "---\nname: loom-implementer\ndescription: Does chores\n---\nDo the chore.\n")
write(
    m / "module.toml",
    'name = "chores"\nversion = "0.0.1"\nsummary = "chores: big ones split into small ones, and a big one is done only when the small ones are"\nrequires = ["core"]\n\n[who]\nproduction = "production loop"\n\n[[kinds]]\nname = "chore"\nprefix = "CHORE"\ndir = "pipeline/chores"\ntemplate = "templates/chore.md"\nloop = "production"\nstatuses = ["open", "doing", "done"]\nterminal = ["done"]\nclaim = { from = "open", to = "doing" }\n\n[[hooks]]\non = "next"\nrun = "{python} {module}/tools/chores.py next"\ndescription = "chores not split up that can be done directly"\n\n[[hooks]]\non = "chore:done"\nrun = "{python} {module}/tools/chores.py enter"\ndescription = "the chores split off are all done"\n\n[[hooks]]\non = "new:chore"\nrun = "{python} {module}/tools/chores.py new"\ndescription = "a finished chore can\'t be split further"\n\n[[hooks]]\non = "context"\nrun = "{python} {module}/tools/chores.py context"\ndescription = "chores split off"\n\n[[hooks]]\non = "check"\nrun = "{python} {module}/tools/chores.py check"\ndescription = "splitting chores"\n',
)
write(
    m / "templates/chore.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n",
)
write(
    m / "tools/chores.py",
    'import json, os, sys\nimport loom\n\npl = loom.Pipeline(loom.project())\nsplit = lambda d: [x for x in pl.of("chore") if d.id in x.lst("from")]      # chores split off from d\nwhat = sys.argv[1]\nif what == "next":\n    print(json.dumps([{"who": "production", "title": "chores that can be done directly", "role": "implementer",\n                       "items": [loom.row(d) for d in pl.of("chore", "open") if not split(d)]}], ensure_ascii=False))\nelif what == "enter":\n    undone = [x.id for x in split(pl.get(os.environ["LOOM_ID"])) if x.status != "done"]\n    if undone:\n        sys.exit(f"chores split off not done yet: {\', \'.join(undone)}")\nelif what == "new":\n    done = [f for f in os.environ.get("LOOM_FROM", "").split() if f in pl.docs and pl.docs[f].status == "done"]\n    if done:\n        sys.exit(f"{\', \'.join(done)} is already done; can\'t be split further")\nelif what == "context":\n    d = pl.get(os.environ["LOOM_ID"])\n    if d.kind == "chore" and split(d):\n        print("# Chores split off\\n" + "\\n".join(loom.fmt(x) for x in split(d)))\nelif what == "check":\n    for d in pl.of("chore", "done"):\n        if any(x.status != "done" for x in split(d)):\n            print(f"{d.id} is done, but what was split off isn\'t")\n            sys.exit(1)\n    print(f"WARN {len(pl.of(\'chore\'))} chores in total")\n',
)

loom("sync")
loom("new", "chore", "move house")
loom("new", "chore", "pack up", "--from", "CHORE-1")
todo = loom("next", "production")
contains(todo, "can be done directly")
contains(todo, "CHORE-2")
absent(todo, "CHORE-1")
contains(loom("show", "CHORE-1", "context"), "split off")
assert re.search(r"^\s*context\s", jget(loom("order", "CHORE-1", "--as", "implementer"), "context"), re.M)
contains(refused(loom, "set", "CHORE-1", "status=done"), "not done yet: CHORE-2")
loom("set", "CHORE-2", "status=done")
loom("set", "CHORE-1", "status=done")
contains(
    refused(loom, "new", "chore", "split another", "--from", "CHORE-1"),
    "can't be split further",
)
assert re.search("WARN.*2 chores in total", loom("check"))
loom("new", "chore", "unpack")
contains(loom("next", "production"), "CHORE-3")
assert jget(loom("order", "CHORE-3", "--as", "implementer"), "token")
contains(loom("show", "CHORE-3"), "status: doing")
