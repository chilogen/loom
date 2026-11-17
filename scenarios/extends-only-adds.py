# Scenario: an extension can only add: two practices setting where the same kind merges are refused, naming both; an extension that tries to change a kind's statuses, or names a status the kind doesn't have, is refused
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; what a kind is can't be extended)
# Approved:
from lib import *


def module(name, body):
    p = EXAMPLE / "project/extensions" / name
    p.mkdir(parents=True)
    write(p / "module.toml", f'name = "{name}"\nversion = "0.1.0"\nsummary = "x"\n\n{body}\n')
    return p


def ext(name, body):
    module(name, f'[[extends]]\nkind = "chore"\n{body}')


def gone(name):
    shutil.rmtree(EXAMPLE / "project/extensions" / name)


# A kind nobody has said where it merges: chores, declared by a practice of their own.
chores = module(
    "chores",
    '[who]\nchores = "chores"\n\n[[kinds]]\nname = "chore"\nprefix = "CHORE"\ndir = "pipeline/chores"\n'
    'template = "templates/chore.md"\nloop = "chores"\nstatuses = ["open", "done"]\nterminal = ["done"]',
)
(chores / "templates").mkdir()
write(
    chores / "templates/chore.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n",
)
ex("next")
ext("alpha", 'merge = { at = "done", into = "main" }')
ext("beta", 'merge = { at = "done", into = "main" }')
out = refused(ex, "next")
contains(out, "alpha")
contains(out, "beta")
gone("beta")
ex("next")
gone("alpha")
ext("gamma", 'statuses = ["open", "doing", "done"]')
refused(ex, "next")
gone("gamma")
ext("delta", 'required = { shipped = ["x"] }')
refused(ex, "next")
