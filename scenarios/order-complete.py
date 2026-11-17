# Scenario: taking an order gives enough to start: role description, the context to use, where it may write, which model tier, the identity to post with
# Checks: design/posting.md "Order: one role, one ID, one claim"
from lib import *
import re

ex("write", "REQ-3", "want", input="Bullets bounce off the mirror wall.\n")
order = json.loads(ex("order", "REQ-3", "--as", "developer"))
assert order["role"]
contains(order["context"], "id: REQ-3")
contains(ex("show", "REQ-3", "want"), "Bullets bounce off the mirror wall")
# Where it may write: dev declares no writable paths; the order names the workspace prepared for it.
assert "writable" in order
contains(order["workspace"], "REQ-3")
assert order["model"]
ex("add", "REQ-3", "said", "text=starting", env={"LOOM_ORDER": order["token"]})
assert re.search(r"REQ-3.*developer", ex("board"))
