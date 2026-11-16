# Scenario: there is no ./loom run, and launch settings left in a project's config or environment start nothing; implementing and reviewing by taking orders directly still works through a send-back, a fix, resubmission and done, and what waits on a human is still listed; scenarios/run, the acceptance entry, is still there
# Checks: REQ-5 Design "remove run and keep the remaining boundary small"
# Approved: quantuzo
from lib import *

# No driver: not a command, not in the help.
contains(refused(ex, "run"), "invalid choice")
absent(ex("-h"), "loom run")

# Launch settings an older project still carries start nothing.
started = Path(str(EXAMPLE) + ".started")
launch = f"touch {started}"
with open(EXAMPLE / "loom.toml", "a") as f:
    f.write(f'\n[run]\ncommand = "{launch}"\n\n[roles.implementer]\nrun = "{launch}"\n')
old = {"LOOM_RUN": launch}
contains(ex("next", env=old), "TASK-4")


def order(role):
    o = json.loads(ex("order", "TASK-4", "--as", role, env=old))
    return {"LOOM_ORDER": o["token"]}


def implement(evidence):
    e = order("implementer")
    ex("add", "TASK-4", "approach", "text=update the collision layer when ownership switches", env=e)
    ex("add", "TASK-4", "evidence", "text=" + evidence, env=e)
    ex("add", "TASK-4", "fix", "fb=BUILD-1#FB-2", "repro=flies toward the wall after bouncing",
       "cause=collision layer not updated after ownership switch", "before=regression test fails",
       "after=regression test passes", env=e)
    ex("set", "TASK-4", "status=review", env=e)


# Implemented, sent back by review, fixed, resubmitted, passed.
implement("tests pass")
e = order("reviewer")
ex("add", "TASK-4", "review", "verdict=reject", "text=edge cases not covered", env=e)
ex("set", "TASK-4", "status=todo", "owner=", env=e)
contains(ex("next", "production"), "TASK-4")
implement("edge cases covered")
e = order("reviewer")
ex("add", "TASK-4", "review", "verdict=pass", env=e)
ex("set", "TASK-4", "status=done", env=e)
out = ex("show", "TASK-4")
for text in ("reject", "edge cases covered", "status: done"):
    contains(out, text)
absent(ex("next", "production"), "TASK-4")
assert not started.exists()

# What waits on a human is still listed.
contains(ex("next", "human"), "human")
assert json.loads(ex("next", "human", "--json"))["others"]

# Acceptance still goes through scenarios/run.
assert os.access(LOOM / "scenarios/run", os.X_OK)
contains(refused(command, [LOOM / "scenarios/run", "no-such-scenario"]), "only Python scenarios")
