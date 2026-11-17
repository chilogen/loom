# Scenario: in a project with nothing but dev, dropping a requirement without decided_by is refused, an Agent can't supply it, a human can, and the ledger shows who
# Checks: REQ-33 Design 4 "Dropping a requirement records which human decided it"
# Approved: quantuzo
from lib import *

plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)

loom("new", "requirement", "double jump")
contains(refused(loom, "set", "REQ-1", "status=dropped"), "decided_by")
contains(refused(loom, "set", "REQ-1", "status=dropped", "decided_by=quantuzo"), "LOOM_GATE_BY")
contains(loom("show", "REQ-1"), "status: wanted")
loom("set", "REQ-1", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", "REQ-1"), "status: dropped")
contains(loom("show", "REQ-1"), "decided_by: quantuzo")
contains(loom("history", "REQ-1"), "quantuzo")
