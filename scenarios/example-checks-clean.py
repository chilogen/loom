# Scenario: the example project scenarios/run builds from modules/weave/examples passes ./loom check, and the scenario sees it has deliverables, so it can't pass while checking nothing
# Checks: FIX-5 Guard; design/two-histories.md "What follows"
# Approved: quantuzo
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import *

out = ex("check")
if "7 deliverables, 0 errors" not in out:
    fail(f"check didn't count the example's 7 deliverables with 0 errors: {out}")
