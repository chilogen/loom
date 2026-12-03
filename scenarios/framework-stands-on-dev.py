# Scenario: the framework repository stands on dev: a requirement lands only when scenarios/run passes; a defect is fixed only after a human approves its guarding scenario; the repository enables core, dev and loom-dev, and the requirement is dev's, not loom-dev's; the developer role and the entry guide carry both dev's text and loom-dev's
# Checks: REQ-36 Design 1 "This repository enables dev with verify = scenarios/run; loom-dev declares no kind" and 2 "loom-dev keeps only what dev can't say for every project"; REQ-37 Design 2 (open → fixing → fixed)
from lib import *
import shlex

fw = framework().resolve()
human = {"LOOM_GATE_BY": "quantuzo"}

# scenarios/run is a fixture here: it says no until a marker exists. The real suite never runs inside a scenario.
passing = Path(str(GAME) + ".scenarios-pass")
write(
    "scenarios/run",
    f"#!/bin/sh\nif [ -e {shlex.quote(str(passing))} ]; then echo fixture-scenarios-pass; exit 0; fi\n"
    "echo fixture-scenarios-said-no; exit 1\n",
)
os.chmod("scenarios/run", 0o755)
git("commit", "-q", "-m", "scenarios/run fixture", "--", "scenarios/run")


def taken(id):
    order = json.loads(loom("order", id, "--as", "developer"))
    os.chdir(order["workspace"])
    return {"LOOM_ORDER": order["token"]}


# A requirement lands only when scenarios/run passes, and Results names it.
loom("new", "requirement", "readable page")
e = taken("REQ-1")
loom("write", "REQ-1", "design", input="Every page reads on its own.\n", env=e)
loom("write", "REQ-1", "scenarios", input="- page-reads-alone.py: a reader finds the title\n", env=e)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", "REQ-1", "traced=yes", env=e)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", "REQ-1", "status=building", env=e)
write("page.txt", "page\n")
git("add", "-A")
git("commit", "-q", "-m", "[REQ-1] readable page")
contains(refused(loom, "set", "REQ-1", "status=done", env=e), "fixture-scenarios-said-no")
contains(loom("show", "REQ-1"), "status: building")
write(passing, "")
loom("set", "REQ-1", "status=done", env=e)
os.chdir(fw)
shown = loom("show", "REQ-1")
contains(shown, "status: done")
contains(loom("show", "REQ-1", "results"), "scenarios/run")

# A defect is worked on (fixing), and so fixed, only after a human approves its guarding scenario.
loom("new", "defect", "a page lost its heading",
     "--set", "violates=REQ-1", "--set", "repro=open a page → no heading")
e = taken("FIX-1")
loom("write", "FIX-1", "guard", input="- page-keeps-heading.py: fails before the fix\n", env=e)
write("page.txt", "# page\n")
git("add", "-A")
git("commit", "-q", "-m", "[FIX-1] a page lost its heading")
contains(refused(loom, "set", "FIX-1", "status=fixing", env=e), "scenario_by")
contains(loom("show", "FIX-1"), "status: open")
loom("set", "FIX-1", "scenario_by=quantuzo", env=human)
loom("set", "FIX-1", "status=fixing", env=e)
loom("set", "FIX-1", "status=fixed", "caused_by=REQ-1", env=e)
os.chdir(fw)
contains(loom("show", "FIX-1"), "status: fixed")

# The repository enables core, dev and loom-dev; the requirement is dev's deliverable, and loom-dev declares none.
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev", "loom-dev"}, enabled


def module_section(name):
    text = Path("AGENTS.md").read_text()
    start = text.index(f"\n### {name} ")
    end = text.find("\n### ", start + 1)
    return text[start:end if end != -1 else len(text)]


contains(module_section("dev"), "Deliverables: REQ (requirement)")
absent(module_section("loom-dev"), "Deliverables:")


# The developer role and the entry guide carry both dev's text and loom-dev's.
def body(path):
    return [l for l in path.read_text().split("---\n", 2)[2].splitlines() if l.strip()]


role = loom("role", "developer")
guide = loom("guide", "loom")
for module in (LOOM / "modules/dev", fw / "project/extensions/loom-dev"):
    for line in body(module / "agents/developer.md"):
        contains(role, line)
    for line in body(module / "skills/loom/SKILL.md"):
        contains(guide, line)
contains(role, "scenarios/run")
