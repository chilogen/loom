# Scenario: running ./loom show <ID> <part> on an older deliverable missing a legal template section (such as Trace) still refuses, but hints that ./loom write <ID> <anchor> adds it; truly unknown section names are refused without that hint
# Checks: FIX-30; REQ-49 Design 4 "Upgrade compatibility for existing ledgers"
from lib import *

absent(ex("show", "REQ-2"), "trace ")

err = refused(ex, "show", "REQ-2", "trace")
contains(err, "has no part")
contains(err, "./loom write REQ-2 trace")

err_title = refused(ex, "show", "REQ-2", "Trace")
contains(err_title, "./loom write REQ-2 trace")

err_unknown = refused(ex, "show", "REQ-2", "nonexistent")
contains(err_unknown, "has no part")
absent(err_unknown, "./loom write")

token = jget(ex("order", "REQ-2", "--as", "developer"), "token")
ex("write", "REQ-2", "trace", input="Touches game/parry.txt; REQ-1 still holds.\n", env={"LOOM_ORDER": token})
contains(ex("show", "REQ-2", "trace"), "REQ-1 still holds")
