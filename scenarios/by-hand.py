# Scenario: the finalization card waits for a human; once the human approves on the page it counts, and the ledger records it was approved by hand
# Checks: design/posting.md "Doing and judging each have their own entry"
# Approved: quantuzo
from lib import *

thread_in_review()
contains(ex("next", "human"), "THREAD-2")
by_hand("THREAD-2", "status=production")
contains(ex("show", "THREAD-2"), "status: production")
contains(ex("history", "THREAD-2"), "by hand")
absent(ex("next", "human"), "THREAD-2")
