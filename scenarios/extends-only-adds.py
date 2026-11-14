# Scenario: an extension can only add: two practices setting where the same kind merges are refused, naming both; an extension that tries to change a kind's statuses, or names a status the kind doesn't have, is refused
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; what a kind is can't be extended)
# Approved: quantuzo
from lib import *


def ext(name, body):
    p = EXAMPLE / "project/extensions" / name
    p.mkdir(parents=True)
    write(
        p / "module.toml",
        f'name = "{name}"\nversion = "0.1.0"\nsummary = "x"\n\n[[extends]]\nkind = "task"\n{body}\n',
    )


def gone(name):
    shutil.rmtree(EXAMPLE / "project/extensions" / name)


ext("alpha", 'merge = { at = "done", into = "main" }')
ext("beta", 'merge = { at = "done", into = "main" }')
out = refused(ex, "next")
contains(out, "alpha")
contains(out, "beta")
gone("beta")
ex("next")
gone("alpha")
ext("gamma", 'statuses = ["todo", "done"]')
refused(ex, "next")
gone("gamma")
ext("delta", 'required = { shipped = ["x"] }')
refused(ex, "next")
