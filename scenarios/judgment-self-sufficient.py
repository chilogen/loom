# Scenario: every judgment put before a human can be read in full and made in one place: what to judge, on what basis, what each option leads to
# Checks: design/posting.md "Doing and judging each have their own entry", "./loom explains everything itself"
# Approved:
from lib import *

ex("write", "REQ-2", "design", input="The cue flashes 0.2 s before the judgment window.\n")
cards = [c for c in json.loads(ex("next", "human", "--json"))["judgments"] if c["id"] == "REQ-2"]
card = next(c for c in cards if c["gate"] == "design")
contains(card["what"], "REQ-2")
contains(card["basis"], "0.2 s before the judgment window")
assert card["options"][0]["then"]
