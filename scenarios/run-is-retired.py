# Scenario: there is no ./loom run, and launch settings left in a project's config or environment start nothing; developing by taking orders directly still works through a refused landing, a fix, a second landing and done, and what waits on a human is still listed; scenarios/run, the acceptance entry, is still there
# Checks: REQ-5 Design "remove run and keep the remaining boundary small"
from lib import *

# No driver: not a command, not in the help.
contains(refused(ex, "run"), "invalid choice")
absent(ex("-h"), "loom run")

# Launch settings an older project still carries start nothing.
started = Path(str(EXAMPLE) + ".started")
launch = f"touch {started}"
with open(EXAMPLE / "loom.toml", "a") as f:
    f.write(f'\n[run]\ncommand = "{launch}"\n\n[roles.developer]\nrun = "{launch}"\n'
            '\n[module.dev]\nverify = "test -f wall.txt || { echo no-wall-yet; exit 1; }"\n')
git("-C", EXAMPLE, "commit", "-q", "-m", "launch settings and acceptance", "--", "loom.toml")
old = {"LOOM_RUN": launch}
contains(ex("next", env=old), "REQ-3")


def order():
    o = json.loads(ex("order", "REQ-3", "--as", "developer", env=old))
    return {"LOOM_ORDER": o["token"]}, Path(o["workspace"])


def at(where, *args, **kw):
    return command([sys.executable, LOOM / "loom.py", "--root", where, *args], **kw)


# Developed, refused at landing, fixed, landed.
e, ws = order()
at(ws, "write", "REQ-3", "design", input="Bullets bounce off the mirror wall.\n", env=e)
at(ws, "write", "REQ-3", "scenarios", input="- a bullet comes back off the wall\n", env=e)
at(ws, "set", "REQ-3", "design_by=amy", "scenarios_by=amy", env={"LOOM_GATE_BY": "amy"})
at(ws, "set", "REQ-3", "status=building", env=e)
contains(refused(at, ws, "set", "REQ-3", "status=done", env=e), "no-wall-yet")
contains(ex("next", env=old), "REQ-3")
write(ws / "wall.txt", "mirror\n")
git("-C", ws, "add", "-A")
git("-C", ws, "commit", "-q", "-m", "[REQ-3] mirror wall")
at(ws, "set", "REQ-3", "status=done", env=e)
out = ex("show", "REQ-3")
contains(out, "status: done")
contains(ex("show", "REQ-3", "results"), "test -f wall.txt")
absent(ex("next"), "REQ-3")
assert not started.exists()

# What waits on a human is still listed: the example's REQ-2 judgments, and an open question.
ex("add", "REQ-2", "question", "text=does the cue show in hard mode?")
contains(ex("next", "human"), "REQ-2")
assert json.loads(ex("next", "human", "--json"))["others"]

# Acceptance still goes through scenarios/run.
assert os.access(LOOM / "scenarios/run", os.X_OK)
contains(refused(command, [LOOM / "scenarios/run", "no-such-scenario"]), "only Python scenarios")
