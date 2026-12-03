# Scenario: in a project with nothing but dev, what acceptance runs is a setting: a failing verify refuses done (and fixed) and keeps the status; a passing one records its evidence in Results; with none set, done goes through and Results says no program checked it
# Checks: REQ-33 Design 3 "Acceptance is a setting, its evidence comes from a program"; REQ-37 Design 2 (open → fixing → fixed)
from lib import *

plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
human = {"LOOM_GATE_BY": "quantuzo"}
NO = "echo acceptance-said-no; exit 1"
YES = "test -e loom.toml"


def acceptance(cmd):
    """Set (or leave unset) the project's dev verify command, committed where we stand."""
    p = Path("loom.toml")
    text = p.read_text().split("[module.dev]")[0].rstrip() + "\n"
    p.write_text(text + f"\n[module.dev]\nverify = {json.dumps(cmd)}\n")
    git("commit", "-q", "-m", f"acceptance: {cmd}", "--", "loom.toml")


def building(title):
    """A requirement past both gates, worked in its workspace; returns its ID and order env."""
    os.chdir(plain)
    id = loom("new", "requirement", title).split()[0]
    order = json.loads(loom("order", id, "--as", "developer"))
    e = {"LOOM_ORDER": order["token"]}
    os.chdir(order["workspace"])
    loom("write", id, "design", input=f"{title}.\n", env=e)
    loom("write", id, "scenarios", input="- how we will know\n", env=e)
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n", env=e)
    loom("set", id, "traced=yes", env=e)
    loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
    loom("set", id, "status=building", env=e)
    write(f"{id}.txt", title + "\n")
    git("add", "-A")
    git("commit", "-q", "-m", f"[{id}] {title}")
    return id, e


def results(id):
    return loom("show", id, "results")


# None set: done goes through, and Results says no program checked it.
first, e = building("nothing set")
loom("set", first, "status=done", env=e)
os.chdir(plain)
contains(loom("show", first), "status: done")
contains(results(first).lower(), "no program")

# Failing: done is refused and the status stays; passing: done, with the evidence in Results.
second, e = building("checked by a program")
acceptance(NO)
contains(refused(loom, "set", second, "status=done", env=e), "acceptance-said-no")
contains(loom("show", second), "status: building")
acceptance(YES)
loom("set", second, "status=done", env=e)
os.chdir(plain)
contains(loom("show", second), "status: done")
contains(results(second), YES)

# A defect: a failing verify refuses fixed and the status stays.
os.chdir(plain)
loom("new", "defect", "a page lost its heading",
     "--set", f"violates={second}", "--set", "repro=open a page → no heading")
order = json.loads(loom("order", "FIX-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
os.chdir(order["workspace"])
loom("write", "FIX-1", "guard", input="- the heading check fails before the fix\n", env=e)
loom("set", "FIX-1", "scenario_by=quantuzo", env=human)
loom("set", "FIX-1", "status=fixing", env=e)
acceptance(NO)
contains(refused(loom, "set", "FIX-1", "status=fixed", f"caused_by={second}", env=e),
         "acceptance-said-no")
contains(loom("show", "FIX-1"), "status: fixing")
