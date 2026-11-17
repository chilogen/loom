# Scenario: the example project scenarios/run builds from modules/game-dev/examples is a game on dev and game-dev, written as requirements, and passes ./loom check; the scenario sees what the example holds, so it can't pass while checking nothing: one requirement done with both judgments, one waiting on a human for both, one wanted with nobody on it, one dropped by a human
# Checks: FIX-5 Guard; design/two-histories.md "What follows"; REQ-34 Design 3 "The example project is rewritten as requirements"
# Approved:
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import *
import re

out = ex("check")
if "4 deliverables, 0 errors" not in out:
    fail(f"check didn't count the example's 4 requirements with 0 errors: {out}")
enabled = {l.split()[1] for l in ex("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev", "game-dev"}, enabled
names = sorted(p.name for p in (EXAMPLE / ".ledger/requirements").glob("*.md"))
for prefix in ("5-REQ-1-", "4-REQ-2-", "4-REQ-3-", "6-REQ-4-"):
    assert any(n.startswith(prefix) for n in names), (prefix, names)


def field(id, name):
    m = re.search(rf"^{name}: *(.*)$", ex("show", id), re.M)
    return m.group(1).strip() if m else ""


assert field("REQ-1", "status") == "done"
assert field("REQ-1", "design_by") and field("REQ-1", "scenarios_by")
assert field("REQ-2", "status") == "wanted"
cards = {c["gate"] for c in json.loads(ex("next", "human", "--json"))["judgments"] if c["id"] == "REQ-2"}
assert cards == {"design", "scenarios"}, cards
assert field("REQ-3", "status") == "wanted" and not field("REQ-3", "owner")
assert field("REQ-4", "status") == "dropped" and field("REQ-4", "decided_by")
absent(Path(EXAMPLE / "README.md").read_text(), "THREAD")
