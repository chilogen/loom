# Scenario: once an order has been taken over by someone else, the original executor can no longer post
# Checks: design/posting.md "Order" — when the claim lapses, the identity lapses with it
# Approved:
from lib import *

old = jget(ex("order", "REQ-3", "--as", "developer"), "token")
new = jget(
    ex(
        "order",
        "REQ-3",
        "--as",
        "developer",
        "--takeover",
        env={"LOOM_STALE_AFTER_HOURS": "0"},
    ),
    "token",
)
refused(
    ex, "add", "REQ-3", "said", "text=I'm still writing", env={"LOOM_ORDER": old}
)
ex("add", "REQ-3", "said", "text=carrying on", env={"LOOM_ORDER": new})
