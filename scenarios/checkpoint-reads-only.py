# Scenario: ./loom checkpoint writes nothing to the ledger: it lists the deliverables this session wrote (by the session recorded on ledger commits, not by a boundary mark), gives the same answer however often it's run, and still says where each kind of decision is written back; with no session known, it lists what this author wrote recently
# Checks: REQ-17 "Design": reading never writes the ledger; "this session" is computed from Loom-Session
# Approved: quantuzo
from lib import *

for key in ("CLAUDE_CODE_SESSION_ID", "CLAUDECODE", "LOOM_SESSION"):
    os.environ.pop(key, None)


def ledger():
    return git("-C", EXAMPLE, "rev-parse", "refs/loom/ledger")


ex("add", "THREAD-1", "fr", "text=dash stays at 3 tiles", env={"LOOM_SESSION": "other"})
ex("add", "THREAD-2", "fr", "text=the cue flashes red", env={"LOOM_SESSION": "this"})
before = ledger()
out = ex("checkpoint", env={"LOOM_SESSION": "this"})
assert ledger() == before
contains(out, "THREAD-2")
absent(out, "THREAD-1")
contains(out, "./loom resolve <ID>#<entry>")
assert ex("checkpoint", env={"LOOM_SESSION": "this"}) == out
fresh = ex("checkpoint", env={"LOOM_SESSION": "fresh"})
absent(fresh, "THREAD-1")
absent(fresh, "THREAD-2")
out = ex("checkpoint")
contains(out, "THREAD-1")
contains(out, "THREAD-2")
assert ledger() == before
