# Scenario: if the spec is changed after a human approved it, the approval no longer counts and the finalization card reappears
# Checks: design/posting.md "Doing and judging each have their own entry" — a judgment only holds for the version seen at the time
# Approved: quantuzo
from lib import *

thread_in_review()
by_hand("THREAD-2", "status=production")
absent(ex("next", "human"), "THREAD-2")
ex("add", "THREAD-2", "fr", "text=bullets speed up after a successful parry")
contains(ex("next", "human"), "THREAD-2")
absent(ex("next", "production"), "THREAD-2")
