# Scenario: taking an order gives enough to start: role description, the context to use, where it may write, which model tier, the identity to post with
# Checks: design/posting.md "Order: one role, one ID, one claim"
# Approved: quantuzo
from lib import *

order = json.loads(ex("order", "TASK-4", "--as", "implementer"))
assert order["role"]
contains(order["context"], "AC-")
contains(str(order["writable"]), "TASK-4")
assert order["model"]
ex("add", "TASK-4", "progress", "text=starting", env={"LOOM_ORDER": order["token"]})
import re

assert re.search("TASK-4.*implementer", ex("next", "production"))
