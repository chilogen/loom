# Scenario: a practice whose claim says starting is moving on still moves: claiming a weave task takes it from todo to doing
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — a kind's claim may leave out the status it moves to
# Approved: quantuzo
from lib import *

contains(ex("show", "TASK-4"), "status: todo")
ex("order", "TASK-4", "--as", "implementer")
out = ex("show", "TASK-4")
contains(out, "status: doing")
contains(out, "owner: implementer")
