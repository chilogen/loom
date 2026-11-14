# Scenario: once an order has been taken over by someone else, the original executor can no longer post
# Checks: design/posting.md "Order" — when the claim lapses, the identity lapses with it
# Approved: quantuzo
from lib import *

old = jget(ex("order", "TASK-4", "--as", "implementer"), "token")
new = jget(
    ex(
        "order",
        "TASK-4",
        "--as",
        "implementer",
        "--takeover",
        env={"LOOM_STALE_AFTER_HOURS": "0"},
    ),
    "token",
)
refused(
    ex, "add", "TASK-4", "progress", "text=I'm still writing", env={"LOOM_ORDER": old}
)
ex("add", "TASK-4", "progress", "text=carrying on", env={"LOOM_ORDER": new})
