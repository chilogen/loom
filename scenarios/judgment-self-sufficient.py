# Scenario: every judgment put before a human can be read in full and made in one place: what to judge, on what basis, what each option leads to
# Checks: design/posting.md "Doing and judging each have their own entry", "./loom explains everything itself"
# Approved: quantuzo
from lib import *

thread_in_review()
card = jget(ex("next", "human", "--json"), "judgments.0")
contains(card["what"], "THREAD-2")
contains(card["basis"], "AC-1")
assert card["options"][0]["then"]
