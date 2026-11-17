# Scenario: loom init, by default and with --practice game-dev, gives core, dev and game-dev with game scaffolding and an introduction in terms of requirements; game-dev adds no work item, gate or role of its own; a requirement lands with no thread, task, prototype or playtest, refused while the project's own verify fails
# Checks: REQ-34 Design 1 "A new game repository is dev plus a thin game-dev"
# Approved:
from lib import *
import re


def enabled():
    return {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}


def schema():
    s = json.loads(loom("export", "--schema"))
    return {name: sorted(g["name"] for g in kind["gates"]) for name, kind in s["kinds"].items()}


# The default game repository (GAME, made by a plain loom init) and one made with --practice game-dev are the same.
named = Path(str(GAME) + ".game-dev")
command([sys.executable, LOOM / "loom.py", "init", named, "--practice", "game-dev"])
plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
dev_schema, dev_roles = schema(), loom("role")
for game in (GAME, named):
    os.chdir(game)
    assert enabled() == {"core", "dev", "game-dev"}, enabled()
    assert Path("game").is_dir() and Path("assets").is_dir(), "no game scaffolding"
    assert Path("project/vision.md").is_file(), "no project vision"
    assert not Path("prototypes").exists(), "a prototype directory was laid down"
    intro = Path("README.md").read_text()
    contains(intro, "requirement")
    assert not re.search(r"thread|THREAD|TASK|BUILD|prototype|playtest", intro), intro
    # game-dev declares no work item, gate or role: kinds, gates and roles are dev's.
    assert schema() == dev_schema, (schema(), dev_schema)
    assert loom("role") == dev_roles
    refused(loom, "new", "thread", "parry")
    refused(loom, "new", "task", "parry")
    loom("check")
    loom("sync", "--check")

# A requirement lands in the game repository; the project's own verify decides.
os.chdir(GAME)
human = {"LOOM_GATE_BY": "quantuzo"}
p = Path("loom.toml")
p.write_text(p.read_text() + '\n[module.dev]\nverify = "test -f game/parry.txt || { echo no-parry-yet; exit 1; }"\n')
git("commit", "-q", "-m", "the project's acceptance", "--", "loom.toml")
id = loom("new", "requirement", "parry").split()[0]
order = json.loads(loom("order", id, "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", id, "design", input="A parry reflects the bullet.\n", env=e)
loom("write", id, "scenarios", input="- the bullet comes back\n", env=e)
loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", id, "status=building", env=e)
contains(refused(loom, "set", id, "status=done", env=e), "no-parry-yet")
contains(loom("show", id), "status: building")
write("game/parry.txt", "parry\n")
git("add", "-A")
git("commit", "-q", "-m", f"[{id}] parry")
base = git("rev-parse", "main", cwd=GAME).strip()
loom("set", id, "status=done", env=e)
os.chdir(GAME)
assert git("rev-list", "--count", base + "..main").strip() == "1"
assert "game/parry.txt" in git("show", "--name-only", "--format=", "main")
contains(loom("show", id), "status: done")
loom("check")
