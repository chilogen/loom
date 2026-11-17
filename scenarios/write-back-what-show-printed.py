# Scenario: writing a section back exactly as ./loom show printed it leaves the section as it was: its explanatory comment stays one copy however many times it goes round
# Checks: REQ-22 "A section of free text (design, scenarios, body) is written via ./loom write"; guards FIX-21
# Approved: quantuzo
from lib import *

framework()
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Every judgment card is self-contained.\n")
ledger_file = next(
    n
    for n in git("ls-tree", "-r", "--name-only", "refs/loom/ledger").split()
    if "REQ-1-" in n
)


def stored():
    return git("show", f"refs/loom/ledger:{ledger_file}")


comment = next(l for l in stored().splitlines() if l.startswith("<!-- The principles"))
before = stored().split("## Design", 1)[1].split("## Scenarios", 1)[0]

for _ in range(3):  # read the section, write its body back unchanged
    shown = loom("show", "REQ-1#design")
    loom("write", "REQ-1", "design", input=shown.split("\n", 1)[1])
after = stored().split("## Design", 1)[1].split("## Scenarios", 1)[0]
if stored().count(comment) != 1:
    fail(f"the design comment is stored {stored().count(comment)} times:\n{after}")
assert after == before, f"round trip changed the section:\n{before}\n---\n{after}"

