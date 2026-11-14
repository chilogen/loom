# Scenario: a deliverable's ledger copy holds no sections the practice records in the work record; ./loom export carries the work record, so the page shows how it was made
# Checks: REQ-2 design "Work record on the page"
# Approved: quantuzo
from lib import *
import re

out = ex("new", "task", "work record probe", "--from", "THREAD-1")
id = re.search(r"TASK-[0-9]+", out).group()
p = EXAMPLE / jget(ex("export", id), "path")
assert not re.search("@(approach|evidence)", p.read_text())
ex("add", id, "approach", "text=probe-approach-text")
absent(p.read_text(), "probe-approach-text")
contains(ex("export", id), "probe-approach-text")
