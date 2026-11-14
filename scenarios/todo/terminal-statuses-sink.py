# Scenario: finished deliverables sink in the folder by their kind's terminal statuses, not by two literal words: the first terminal status is tier 5, the others tier 6, and check flags a wrong number
# Checks: FIX-4 Guard; design/two-histories.md "What follows" (sorting is decided by the number at the front of the file name)
# Approved:
import os
from pathlib import Path
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import *

folder = Path(os.environ["EXAMPLE"]) / ".ledger" / "pipeline"


def names(kind):
    return sorted(p.name for p in (folder / kind).iterdir())


# builds: terminal = [triaged, broken]; the example's BUILD-1 is triaged, so it is tier 5, not 4
if not any(n.startswith("5-BUILD-1") for n in names("builds")):
    fail(
        f"a triaged build (the kind's first terminal status) isn't tier 5: {names('builds')}"
    )
# tasks: terminal = [done, cancelled]; cancelling an open task is tier 6
ex("set", "TASK-4", "status=cancelled")
if not any(n.startswith("6-TASK-4") for n in names("tasks")):
    fail(f"a cancelled task (a later terminal status) isn't tier 6: {names('tasks')}")
ex("check")
