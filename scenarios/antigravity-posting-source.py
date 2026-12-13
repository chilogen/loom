# Scenario: An order taken from Antigravity records the harness and conversation without profiles.
# Checks: REQ-58, automatic posting source is independent of profile and native file settings.
from lib import contains, ex, jget

env = {"ANTIGRAVITY_AGENT": "1", "ANTIGRAVITY_CONVERSATION_ID": "design-session"}
order = ex("order", "REQ-3", "--as", "developer", env=env)
assert jget(order, "issued_from") == {"harness": "antigravity", "session": "design-session"}
contains(ex("history", "REQ-3"), "antigravity, session=design-session")
