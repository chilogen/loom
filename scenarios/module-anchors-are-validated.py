# Scenario: engine hook points are declared contracts rather than unchecked strings: the module inventory names every contribution and its source and state, an unknown or misspelled hook is invalid in inventory and check, and a namespaced custom hook works only after its owner declares it
# Checks: REQ-42 Design 5 "Hook points are declared contracts, not unchecked strings" and 6 "Activation is inspectable"
from lib import *

m = EXAMPLE / "project/extensions/probe"
(m / "tools").mkdir(parents=True)
write(
    m / "tools/probe.py",
    'import sys\nprint("probe-ran")\n',
)


def manifest(hook, declaration=""):
    write(
        m / "module.toml",
        'name = "probe"\nversion = "0.1.0"\nsummary = "probe"\n\n'
        + declaration
        + f'\n[[hooks]]\non = "{hook}"\nrun = "{{python}} {{module}}/tools/probe.py"\n'
          'description = "a visible probe"\n',
    )


# A typo does not become a hook that silently never runs.
manifest("workspace:read")
inventory = ex("modules")
for text in ("probe", "extension", "workspace:read", "invalid"):
    contains(inventory, text)
problem = refused(ex, "check")
contains(problem, "workspace:read")
contains(problem.lower(), "unknown")

# An engine-owned point is active and is shown without executing during unrelated commands.
manifest("check")
inventory = ex("modules")
for text in ("probe", "check", "active"):
    contains(inventory, text)
absent(inventory, "probe-ran")
contains(ex("check", combined=True), "probe-ran")

# A module may introduce a custom point, but it must name and own that contract first.
manifest(
    "probe:ping",
    '[[hook_points]]\nname = "probe:ping"\nmode = "condition"\n'
    'description = "run the probe on demand"\n',
)
inventory = ex("modules")
for text in ("probe:ping", "probe", "active"):
    contains(inventory, text)
contains(ex("hook", "probe:ping"), "probe-ran")
