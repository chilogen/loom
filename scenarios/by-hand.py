# Scenario: the design card waits for a human; once the human confirms on the page it counts, and the ledger records it was confirmed by hand
# Checks: design/posting.md "Doing and judging each have their own entry"
# Approved:
from lib import *
import re

# The example's REQ-2 has its design and scenarios written, and nobody has judged either.
contains(ex("next", "human"), "REQ-2")
by_hand("REQ-2", "design_by=")
assert re.search(r"^design_by: *\S", ex("show", "REQ-2"), re.M)
contains(ex("history", "REQ-2"), "by hand")
cards = {c["gate"] for c in json.loads(ex("next", "human", "--json"))["judgments"] if c["id"] == "REQ-2"}
assert cards == {"scenarios"}, cards
