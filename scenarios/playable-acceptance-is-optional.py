# Scenario: dev lands normally without playable-acceptance; enabling the module automatically makes an independent acceptance run over the approved scenarios a condition of landing, with no second workflow choice or play-guide artifact
# Checks: REQ-46 Design "The approved requirement is the only acceptance basis" and "An optional module changes who may complete a requirement"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}


def begin(title, scenarios):
    rid = loom("new", "requirement", title).split()[0]
    order = json.loads(loom("order", rid, "--as", "developer"))
    env = {"LOOM_ORDER": order["token"]}
    os.chdir(order["workspace"])
    loom("write", rid, "design", input=f"{title} is available to the user.\n", env=env)
    loom("write", rid, "scenarios", input=scenarios, env=env)
    loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=env)
    loom("set", rid, "traced=yes", env=env)
    loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
    loom("set", rid, "status=building", env=env)
    return rid, env


# Existing dev behavior is unchanged when the optional module is absent.
plain, pe = begin("show credits", "- open-credits — the user opens the credits from the menu\n")
write("game/credits.txt", "credits\n")
git("add", "-A")
git("commit", "-q", "-m", "credits")
loom("set", plain, "status=done", env=pe)
os.chdir(GAME)

# Enabling the module is the only workflow choice.
loom("enable", "playable-acceptance")
git("add", "-A")
git("commit", "-q", "-m", "enable playable acceptance")
for text in ("playable-acceptance", "acceptance", "requirement:done", "active"):
    contains(loom("modules"), text)

rid, de = begin(
    "pause the game",
    "- open-pause — pressing the pause control opens the pause menu\n"
    "- resume-play — resuming closes the menu and play continues\n",
)
write("game/pause.txt", "pause and resume\n")
git("add", "-A")
git("commit", "-q", "-m", "pause menu")
base = git("rev-parse", "main", cwd=GAME).strip()

problem = refused(loom, "set", rid, "status=done", env=de)
for text in ("independent acceptance", "current candidate", "submit"):
    contains(problem.lower(), text)
assert git("rev-parse", "main", cwd=GAME).strip() == base

acceptance = loom("acceptance", "submit", rid, env=de).split()[0]
assert acceptance.startswith("ACCEPT-"), acceptance
out = loom("next", "acceptance")
contains(out, acceptance)
contains(out, "play-acceptor")

review = json.loads(loom("order", acceptance, "--as", "play-acceptor"))
ae = {"LOOM_ORDER": review["token"]}
loom("add", acceptance, "assessment", "scenario=open-pause", "outcome=pass", "observation=pause menu opened", env=ae)
loom("add", acceptance, "assessment", "scenario=resume-play", "outcome=pass", "observation=play continued", env=ae)
loom("set", acceptance, "status=passed", env=ae)
loom("set", rid, "status=done", env=de)
assert git("rev-list", "--count", base + "..main", cwd=GAME).strip() == "1"

