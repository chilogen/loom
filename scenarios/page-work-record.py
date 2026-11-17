# Scenario: a deliverable's ledger copy holds no sections the practice records in the work record; ./loom export carries the work record, so the page shows how it was made
# Checks: REQ-2 design "Work record on the page"
# Approved:
from lib import *
import re

out = ex("new", "requirement", "work record probe", "--from", "REQ-1")
id = re.search(r"REQ-[0-9]+", out).group()
p = EXAMPLE / jget(ex("export", id), "path")
assert not re.search("@(thoughts|changes|results|left)", p.read_text())
ex("add", id, "thought", "text=probe-thought-text", "by=developer")
absent(p.read_text(), "probe-thought-text")
contains(ex("export", id), "probe-thought-text")
