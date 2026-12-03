# Scenario: submitting a candidate gives a separate play-acceptor order the exact commit plus the already confirmed Design and approved Scenarios, but no invented play guide or developer implementation conversation; the developer keeps the requirement and the acceptor has no product-write scope
# Checks: REQ-46 Design "The approved requirement is the only acceptance basis" and "The acceptance Agent derives and performs the play"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playable-acceptance")
git("add", "-A")
git("commit", "-q", "-m", "playable acceptance")

rid = loom("new", "requirement", "install a wheel").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="The player installs a wheel and drives the cart.\n", env=de)
loom(
    "write",
    rid,
    "scenarios",
    input="- install-wheel — the player installs the wheel through the product interface\n"
    "- drive-cart — after installation the wheel turns and the cart moves\n",
    env=de,
)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("add", rid, "thought", "text=implementation shortcut: set connected directly", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)
write("game/wheel.txt", "installable and drivable\n")
git("add", "-A")
git("commit", "-q", "-m", "wheel candidate")
candidate = git("rev-parse", "HEAD").strip()

acceptance = loom("acceptance", "submit", rid, env=de).split()[0]
review = json.loads(loom("order", acceptance, "--as", "play-acceptor"))
context = review["context"]
for text in (
    rid,
    candidate[:7],
    "The player installs a wheel and drives the cart.",
    "install-wheel",
    "drive-cart",
):
    contains(context, text)
absent(context, "implementation shortcut")
absent(context, "## Play guide")
assert review["writable"] == [], review["writable"]

# The acceptance order is separate; it does not take the requirement from its developer.
shown = loom("show", rid)
contains(shown, "owner: developer")
contains(loom("show", acceptance), f"from: [{rid}]")
role = review["role"].lower()
for text in ("derive", "approved scenarios", "use the product", "do not modify"):
    contains(role, text)

