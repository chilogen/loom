# Scenario: a project whose requirements were written before the template gained Trace stays green under ./loom check (done, dropped and wanted ones alike, the gap only warned); writing trace into an older wanted requirement adds the section at its template place, above Design, and the old content is untouched
# Checks: REQ-49 Design 4 "Upgrade compatibility for existing ledgers"
from lib import *

before = ex("show", "REQ-2")
absent(before, "trace ")
old_design = ex("show", "REQ-2", "design")

out = ex("check", combined=True)
absent(out, "missing section '## Trace")

token = jget(ex("order", "REQ-2", "--as", "developer"), "token")
ex("write", "REQ-2", "trace", input="Touches game/parry.txt; REQ-1 still holds.\n", env={"LOOM_ORDER": token})

after = ex("show", "REQ-2")
parts = after.split("# Parts", 1)[1]
contains(parts, "trace ")
assert parts.index("trace ") < parts.index("design "), parts
contains(ex("show", "REQ-2", "trace"), "REQ-1 still holds")
assert ex("show", "REQ-2", "design") == old_design
absent(ex("show", "REQ-1"), "trace ")
ex("check")
