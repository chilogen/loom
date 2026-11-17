# Scenario: if the design is changed after a human confirmed it, the confirmation no longer counts and the design card reappears
# Checks: design/posting.md "Doing and judging each have their own entry" — a judgment only holds for the version seen at the time
# Approved:
from lib import *


def cards():
    return {c["gate"] for c in json.loads(ex("next", "human", "--json"))["judgments"] if c["id"] == "REQ-2"}


by_hand("REQ-2", "design_by=")
by_hand("REQ-2", "scenarios_by=")
assert cards() == set(), cards()
ex("write", "REQ-2", "design", input="The cue flashes, and bullets speed up after a successful parry.\n")
assert cards() == {"design"}, cards()
contains(refused(ex, "set", "REQ-2", "status=building"), "Confirm design")
