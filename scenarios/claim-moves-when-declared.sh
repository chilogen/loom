# Scenario: a practice whose claim says starting is moving on still moves: claiming a weave task takes it from todo to doing
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — a kind's claim may leave out the status it moves to
# Approved: quantuzo
. "$LOOM/scenarios/lib"
ex show TASK-4 | grep -q "status: todo" || fail "the example's TASK-4 isn't waiting to be claimed"
ex order TASK-4 --as implementer >/dev/null || fail "can't take a weave task's order"
ex show TASK-4 | grep -q "status: doing" || fail "claiming a weave task no longer takes it to doing"
ex show TASK-4 | grep -q "owner: implementer" || fail "claiming a weave task didn't record who"
exit 0
