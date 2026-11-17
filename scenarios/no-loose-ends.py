# Scenario: a deliverable with unresolved entries can't enter a finished status; resolving them, or writing their destination (another deliverable), allows it. Same for every practice, checked by the engine
# Checks: design/project.md "Rules that hold on both sides exist only once" (done only with no loose ends)
# Approved:
from lib import *

m = Path("project/extensions/chores")
(m / "templates").mkdir(parents=True)
write(
    m / "module.toml",
    'name = "chores"\nversion = "0.0.1"\nsummary = "chores: doing them turns up things left undone or undecided"\n\n[who]\nproduction = "production loop"\n\n[[kinds]]\nname = "chore"\nprefix = "CHORE"\ndir = "pipeline/chores"\ntemplate = "templates/chore.md"\nloop = "production"\nstatuses = ["open", "done", "dropped"]\nterminal = ["done", "dropped"]\n\n[[entries]]\nkind = "chore"\nname = "left"\nlabel = "Left undone"\nanchor = "left"\nprefix = "L"\nline = "- [ ] {id} {text}"\nrouted = true\n',
)

write(
    m / "templates/chore.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n\n## Left undone <!-- @left -->\n",
)
loom("sync")
loom("new", "chore", "move house")
loom("new", "chore", "end the lease")
loom("add", "CHORE-1", "left", "text=old sofa not dealt with")
loom("add", "CHORE-1", "left", "text=keys not returned yet")
out = refused(loom, "set", "CHORE-1", "status=done")
contains(out, "L-1")
contains(out, "L-2")
loom("resolve", "CHORE-1#L-1")
contains(refused(loom, "set", "CHORE-1", "status=done"), "L-2")
loom("resolve", "CHORE-1#L-2", "CHORE-2")
loom("set", "CHORE-1", "status=done")
assert list(Path(".ledger/pipeline/chores").glob("5-CHORE-1*.md"))
loom("add", "CHORE-2", "left", "text=deposit not refunded")
contains(refused(loom, "set", "CHORE-2", "status=dropped"), "L-1")
loom("resolve", "CHORE-2#L-1")
loom("set", "CHORE-2", "status=dropped")
assert list(Path(".ledger/pipeline/chores").glob("6-CHORE-2*.md"))
loom("check")
