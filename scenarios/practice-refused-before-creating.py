# Scenario: a practice whose required module can't be enabled is refused, naming that module, and leaves no directory behind; an unknown practice is refused the same way; the same practice requiring a module its scaffold enables is created
# Checks: REQ-34 Design 2 "A practice is chosen once, explicitly, at init"
# Approved:
from lib import *


def practice(where, requires, modules):
    p = Path(str(GAME) + where)
    (p / "scaffold").mkdir(parents=True)
    write(
        p / "module.toml",
        f'name = "desk"\nversion = "0.0.1"\nsummary = "manuscripts go to press"\nrequires = {json.dumps(requires)}\n',
    )
    write(p / "scaffold/loom.toml", f"modules = {json.dumps(modules)}\n")
    return p


def init(practice, where):
    target = Path(str(GAME) + where)
    return target, command([sys.executable, LOOM / "loom.py", "init", target, "--practice", practice],
                           expected=1)


broken = practice(".practice-broken/desk", ["dev", "no-such-module"], ["dev"])
target, out = init(broken, ".paper-broken")
contains(out, "no-such-module")
assert not target.exists(), f"a refused practice left {target} behind"

target, out = init("no-such-practice", ".paper-unknown")
contains(out, "no-such-practice")
assert not target.exists(), f"an unknown practice left {target} behind"

good = practice(".practice-good/desk", ["dev"], ["dev"])
paper = Path(str(GAME) + ".paper")
command([sys.executable, LOOM / "loom.py", "init", paper, "--practice", good])
os.chdir(paper)
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev", "desk"}, enabled
loom("check")
