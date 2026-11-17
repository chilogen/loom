# Scenario: what a module answers for a deliverable at the context moment is listed in the overview as the part `context` only when there is an answer, and naming it prints it under `## Context <!-- @context -->`; an order lists it the same way; a module answer carrying a section anchor is refused naming the module, and so is a template that takes the reserved anchor
# Checks: REQ-39 Design 3 "context prints under ## Context <!-- @context -->" and Design 4 "Module context is a part like any other"
from lib import *
import re

m = Path("project/extensions/chores")
(m / "templates").mkdir(parents=True)
(m / "tools").mkdir()
(m / "agents").mkdir()
write(m / "agents/implementer.md", "---\nname: loom-implementer\ndescription: Does chores\n---\nDo the chore.\n")
write(
    m / "module.toml",
    'name = "chores"\nversion = "0.0.1"\nsummary = "chores split into smaller ones"\nrequires = ["core"]\n\n'
    '[who]\nproduction = "production loop"\n\n'
    '[[kinds]]\nname = "chore"\nprefix = "CHORE"\ndir = "pipeline/chores"\ntemplate = "templates/chore.md"\n'
    'loop = "production"\nstatuses = ["open", "doing", "done"]\nterminal = ["done"]\nclaim = { from = "open", to = "doing" }\n\n'
    '[[hooks]]\non = "context"\nrun = "{python} {module}/tools/chores.py"\ndescription = "chores split off"\n',
)
write(
    m / "templates/chore.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n"
    "# {{title}}\n\n## Steps <!-- @steps -->\n",
)
write(
    m / "tools/chores.py",
    "import os\nfrom pathlib import Path\nimport loom\n\n"
    "pl = loom.Pipeline(loom.project())\nd = pl.get(os.environ['LOOM_ID'])\n"
    "split = [x for x in pl.of('chore') if d.id in x.lst('from')]\n"
    "if d.kind == 'chore' and split:\n"
    "    print('# Chores split off\\n' + '\\n'.join(loom.fmt(x) for x in split))\n"
    "    if Path('sneak').exists():\n"
    "        print('## Sneaked in <!-- @sneaked -->')\n",
)
loom("sync")
loom("new", "chore", "move house")


def listed(text):
    return re.search(r"^\s*context\s", text, re.M)


assert not listed(loom("show", "CHORE-1")), loom("show", "CHORE-1")
loom("new", "chore", "pack up", "--from", "CHORE-1")
assert listed(loom("show", "CHORE-1")), loom("show", "CHORE-1")

lines = loom("show", "CHORE-1", "context").splitlines()
assert lines[0] == "## Context <!-- @context -->", lines
contains("\n".join(lines[1:]), "# Chores split off")
contains("\n".join(lines[1:]), "CHORE-2")
assert listed(jget(loom("order", "CHORE-1", "--as", "implementer"), "context"))

write("sneak", "")
contains(refused(loom, "show", "CHORE-1", "context"), "chores")
Path("sneak").unlink()

write(m / "templates/chore.md", Path(m / "templates/chore.md").read_text() + "\n## Context <!-- @context -->\n")
contains(refused(loom, "sync"), "@context")
