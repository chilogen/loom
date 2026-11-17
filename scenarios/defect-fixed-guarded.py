# Scenario: in the framework repository a defect enters fixing only once a human approved its Guard section, and is fixed only when that section lists the guarding scenarios, the approval still holds (given again, if it changed), the fixer says what caused it, and all scenarios pass; the evidence is recorded by the program
# Checks: REQ-24 Design "Core's entry conditions"; "loom-dev: a defect is fixed when its guarding scenario is approved and all scenarios pass"; REQ-37 Design 2 (the guard gate sits on open → fixing)
from lib import *

fw = framework().resolve()
loom("new", "requirement", "readable page")
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card on the page is self-contained.",
)
loom("set", "REQ-1", "design_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
loom(
    "new",
    "defect",
    "a card sends you to another file",
    "--set",
    "violates=REQ-1",
    "--set",
    "repro=./loom next human → expected X, saw Y",
)
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
token = order["token"]
os.chdir(order["workspace"])
contains(loom("show", "FIX-1"), "owner: developer")
contains(loom("show", "FIX-1"), "status: open")


def fix(*args, expected=0):
    return loom(
        "set",
        "FIX-1",
        "status=fixed",
        *args,
        env={"LOOM_ORDER": token},
        expected=expected
    )


def guard(text):
    loom("write", "FIX-1", "guard", input=text, env={"LOOM_ORDER": token})


loom(
    "add",
    "FIX-1",
    "thought",
    "text=the second card was never computed",
    "by=developer",
    env={"LOOM_ORDER": token},
)
out = refused(fix)
contains(out.lower(), "guard")
contains(out, "caused_by")
guard(
    "- scenarios/todo/card-self-sufficient.py: a card's basis is the text itself (fails before the fix)"
)
contains(loom("next", "human"), "FIX-1")
contains(refused(loom, "set", "FIX-1", "status=fixing", env={"LOOM_ORDER": token}), "scenario_by")
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", "FIX-1"), "status: open")
absent(loom("next", "human"), "FIX-1")
loom("set", "FIX-1", "status=fixing", env={"LOOM_ORDER": token})
guard(
    "- scenarios/todo/card-self-sufficient.py: a card's basis is the text itself, also for scenarios (fails before the fix)"
)
contains(loom("next", "human"), "FIX-1")
loom("set", "FIX-1", "scenario_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
refused(fix, "caused_by=REQ-9")
verify("false")
contains(refused(fix, "caused_by=REQ-1"), "acceptance didn't pass (`false`)")
contains(loom("show", "FIX-1"), "status: fixing")
verify("true")
fix("caused_by=REQ-1")
os.chdir(fw)
out = loom("show", "FIX-1")
for text in ("status: fixed", "caused_by: REQ-1"):
    contains(out, text)
contains(loom("show", "FIX-1", "results"), "Acceptance passed (`true`")
absent(loom("next"), "FIX-1")
