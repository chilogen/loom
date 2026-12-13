# Scenario: in a project with nothing but dev, a requirement goes wanted → both human gates → building → done as one commit on main, worked in the workspace the order returns, with the same commands as the framework repository; editing an approved Design brings back only the design card and editing approved Scenarios only the acceptance card; said lands in the ledger while thought, change and result land in the work record
# Checks: REQ-33 Design 1 "dev is today's loom-dev requirement, moved upstream" and 6 "This step only adds dev and loom init --practice dev"
from lib import *

plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev"}, enabled

loom("new", "requirement", "readable page")
contains(loom("show", "REQ-1"), "status: wanted")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
e = {"LOOM_ORDER": order["token"]}
human = {"LOOM_GATE_BY": "quantuzo"}
workspace = Path(order["workspace"]).resolve()
assert workspace != plain.resolve()
os.chdir(workspace)


def cards():
    return {
        c["gate"]
        for c in json.loads(loom("next", "human", "--json"))["judgments"]
        if c["id"] == "REQ-1"
    }


contains(refused(loom, "set", "REQ-1", "status=building", env=e), "Design")
loom("write", "REQ-1", "design", input="Every page reads on its own.\n", env=e)
loom("write", "REQ-1", "scenarios", input="- a reader finds the title\n", env=e)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", "REQ-1", "traced=yes", env=e)
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "design_by")
loom("set", "REQ-1", "design_by=quantuzo", env=human)
contains(refused(loom, "set", "REQ-1", "status=building", env=e), "scenarios_by")
loom("set", "REQ-1", "scenarios_by=quantuzo", env=human)
assert cards() == set(), cards()

loom("write", "REQ-1", "design", input="Every page reads on its own, offline too.\n", env=e)
assert cards() == {"design"}, cards()
loom("set", "REQ-1", "design_by=quantuzo", env=human)
loom("write", "REQ-1", "scenarios", input="- a reader finds the title offline\n", env=e)
assert cards() == {"scenarios"}, cards()
loom("set", "REQ-1", "scenarios_by=quantuzo", env=human)
assert cards() == set(), cards()

loom("set", "REQ-1", "status=building", env=e)
contains(loom("show", "REQ-1"), "status: building")

loom("add", "REQ-1", "said", "text=it has to read on its own", "by=quantuzo")
loom("add", "REQ-1", "thought", "text=one heading per page", env=e)
loom("add", "REQ-1", "change", "text=pages gained a heading", env=e)
loom("add", "REQ-1", "result", "text=the heading shows offline", env=e)
git("grep", "-q", "it has to read on its own", "refs/loom/ledger")
for text in ("one heading per page", "pages gained a heading", "the heading shows offline"):
    refused(git, "grep", "-q", text, "refs/loom/ledger")
write("page.txt", "page\n")
git("add", "-A")
git("commit", "-q", "-m", "[REQ-1] readable page")
for text in ("one heading per page", "pages gained a heading", "the heading shows offline"):
    git("grep", "-q", text, "refs/loom/work/REQ-1")

base = git("rev-parse", "main").strip()
loom("set", "REQ-1", "status=done", env=e)
os.chdir(plain)
assert git("rev-list", "--count", base + "..main").strip() == "1"
assert git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")
assert "page.txt" in git("show", "--name-only", "--format=", "main")
for text in ("one heading per page", "pages gained a heading", "the heading shows offline"):
    git("grep", "-q", text, "main")
contains(loom("show", "REQ-1"), "status: done")
loom("check")
