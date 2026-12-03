# Scenario: with prototype enabled, a prototype is made under prototypes/ in its requirement's workspace and its tuning (the change and the human's words) is recorded in the requirement's work record; neither is on main until the requirement lands, and both are after; production code referencing prototypes/ is flagged by ./loom check, naming the file
# Checks: REQ-35 Design 3 "Prototypes become an optional module … it reaches main only by landing; tuning records and the rule that production code doesn't reference prototypes come along"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert "prototype" in enabled, enabled

id = loom("new", "requirement", "parry").split()[0]
order = json.loads(loom("order", id, "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
ws = Path(order["workspace"])
os.chdir(ws)
Path("prototypes/parry").mkdir(parents=True)
write("prototypes/parry/main.gd", "var window = 9\n")
loom("add", id, "tuning", "change=parry window 6 → 9 frames", "said=too tight, I keep missing it", env=e)
git("add", "-A")
git("commit", "-q", "-m", f"[{id}] parry prototype")
contains(Path(f"records/{id}.md").read_text(), "6 → 9 frames")


def on_main(path):
    return git("ls-tree", "-r", "--name-only", "main", "--", path, cwd=GAME).strip()


assert not on_main("prototypes"), "the prototype reached main before landing"
assert not on_main(f"records/{id}.md"), "the tuning reached main before landing"

# Production code that references the prototype is flagged; taking the reference out clears it.
write("game/parry.gd", 'const Parry = preload("res://prototypes/parry/main.gd")\n')
git("add", "-A")
git("commit", "-q", "-m", f"[{id}] parry leans on the prototype")
contains(refused(loom, "check"), "game/parry.gd")
write("game/parry.gd", "const WINDOW = 9\n")
git("add", "-A")
git("commit", "-q", "-m", f"[{id}] parry rewritten for production")
loom("check")

loom("write", id, "design", input="A parry reflects the bullet within 9 frames.\n", env=e)
loom("write", id, "scenarios", input="- the bullet comes back\n", env=e)
loom("write", id, "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", id, "traced=yes", env=e)
loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", id, "status=building", env=e)
loom("set", id, "status=done", env=e)
os.chdir(GAME)
assert on_main("prototypes/parry/main.gd"), "the prototype didn't land with its requirement"
contains(git("show", f"main:records/{id}.md"), "6 → 9 frames")
contains(git("show", f"main:records/{id}.md"), "too tight, I keep missing it")
