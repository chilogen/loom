# Scenario: initialization refuses an unknown capability, contradictory overrides, or removal of a practice base module before creating the destination, and names the relevant choices
# Checks: REQ-43 Design 2 and 6
from lib import *


practice = Path(str(GAME) + ".capability-refusal/desk")
(practice / "scaffold").mkdir(parents=True)
write(
    practice / "module.toml",
    'name = "desk"\n'
    'version = "0.0.1"\n'
    'summary = "manuscripts go through an editorial desk"\n'
    'requires = ["dev"]\n\n'
    '[init]\n'
    'capabilities = ["prototype", "playtest-kit"]\n'
    'recommended = ["prototype"]\n',
)
write(practice / "scaffold/loom.toml", 'modules = ["dev"]\n')


def refused_init(suffix, *choices):
    target = Path(str(GAME) + suffix)
    out = command([
        sys.executable, LOOM / "loom.py", "init", target, "--practice", practice,
        *choices,
    ], expected=1)
    assert not target.exists(), f"a refused initialization left {target} behind"
    contains(out, "prototype")
    contains(out, "playtest-kit")
    return out


contains(refused_init(".capability-unknown", "--with", "no-such-capability"), "no-such-capability")
contains(refused_init(".capability-contradiction", "--with", "prototype", "--without", "prototype"), "both")
contains(refused_init(".capability-base", "--without", "dev"), "base")

# A practice with no initialization metadata retains its existing base-only behavior.
legacy = Path(str(GAME) + ".capability-legacy/desk")
(legacy / "scaffold").mkdir(parents=True)
write(legacy / "module.toml", 'name = "desk"\nversion = "0.0.1"\nsummary = "legacy desk"\nrequires = ["dev"]\n')
write(legacy / "scaffold/loom.toml", 'modules = ["dev"]\n')
target = Path(str(GAME) + ".capability-legacy-project")
command([sys.executable, LOOM / "loom.py", "init", target, "--practice", legacy])
assert 'modules = ["dev"]' in (target / "loom.toml").read_text()
