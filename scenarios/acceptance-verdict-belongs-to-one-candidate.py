# Scenario: the play-acceptor must post one sourced outcome for every approved scenario; fail or unable-to-assess returns observations and cannot land, all-pass permits only the exact candidate assessed, and a later product commit makes that pass stale until another independent run passes
# Checks: REQ-46 Design "A verdict is structured evidence" and "Failure returns to development; change invalidates acceptance"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playable-acceptance")
git("add", "-A")
git("commit", "-q", "-m", "playable acceptance")

rid = loom("new", "requirement", "reset the cart").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="Reset returns the cart and play can continue.\n", env=de)
loom(
    "write",
    rid,
    "scenarios",
    input="- return-cart — reset returns the cart to its starting position\n"
    "- continue-play — the cart remains controllable after reset\n",
    env=de,
)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)
write("game/reset.txt", "returns but input stays disabled\n")
git("add", "-A")
git("commit", "-q", "-m", "first reset candidate")

first = loom("acceptance", "submit", rid, env=de).split()[0]
review = json.loads(loom("order", first, "--as", "play-acceptor"))
ae = {"LOOM_ORDER": review["token"]}
loom("add", first, "assessment", "scenario=return-cart", "outcome=pass", "observation=cart returned", env=ae)
missing = refused(loom, "set", first, "status=passed", env=ae)
for text in ("continue-play", "missing"):
    contains(missing.lower(), text)
loom("add", first, "assessment", "scenario=continue-play", "outcome=fail", "observation=input stayed disabled", "evidence=reset.png", env=ae)
loom("set", first, "status=failed", env=ae)
contains(loom("show", rid, "context"), "input stayed disabled")
contains(refused(loom, "set", rid, "status=done", env=de).lower(), "failed")

# The developer changes the same requirement and another independent run assesses it.
write("game/reset.txt", "returns and remains controllable\n")
git("add", "-A")
git("commit", "-q", "-m", "reset keeps input")
accepted_commit = git("rev-parse", "HEAD").strip()
second = loom("acceptance", "submit", rid, env=de).split()[0]
review2 = json.loads(loom("order", second, "--as", "play-acceptor"))
ae2 = {"LOOM_ORDER": review2["token"]}
loom("add", second, "assessment", "scenario=return-cart", "outcome=pass", "observation=cart returned", env=ae2)
loom("add", second, "assessment", "scenario=continue-play", "outcome=pass", "observation=cart drove again", env=ae2)
loom("set", second, "status=passed", env=ae2)
contains(loom("history", second).lower(), "play-acceptor")

# A later edit cannot inherit that pass.
write("game/reset.txt", "returns, remains controllable, changed afterwards\n")
git("add", "-A")
git("commit", "-q", "-m", "candidate changed")
stale = refused(loom, "set", rid, "status=done", env=de)
for text in (second, accepted_commit[:7], "stale"):
    contains(stale.lower(), text.lower())

# Unable-to-assess is explicit and also cannot stand in for a pass.
third = loom("acceptance", "submit", rid, env=de).split()[0]
review3 = json.loads(loom("order", third, "--as", "play-acceptor"))
ae3 = {"LOOM_ORDER": review3["token"]}
loom("add", third, "assessment", "scenario=return-cart", "outcome=unable", "observation=the product could not be started", env=ae3)
loom("add", third, "assessment", "scenario=continue-play", "outcome=unable", "observation=the product could not be started", env=ae3)
loom("set", third, "status=unable", env=ae3)
contains(refused(loom, "set", rid, "status=done", env=de).lower(), "unable")

