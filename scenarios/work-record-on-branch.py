# Scenario: what others need to see right away in a requirement (said, design) goes into the ledger; how it was made (thoughts, changes) goes into the work record on the executor's branch, travelling with that branch's commits, invisible from other branches; even a long section is written only through ./loom
# Checks: design/two-histories.md "The ledger records only facts others need to see right away"
from lib import *

fw = framework().resolve()
loom("new", "requirement", "readable page")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
token = order["token"]
os.chdir(order["workspace"])
e = {"LOOM_ORDER": token}
loom("add", "REQ-1", "said", "text=it has to be understandable", "by=quantuzo")
loom(
    "write",
    "REQ-1",
    "design",
    input="Every judgment card is self-contained.\nRender the basis as Markdown.\n",
    env=e,
)
git("grep", "-q", "it has to be understandable", "refs/loom/ledger")
git("grep", "-q", "the basis as Markdown", "refs/loom/ledger")
loom("add", "REQ-1", "thought", "text=render with marked, no framework", env=e)
loom(
    "add", "REQ-1", "change", "text=the basis switched from pre to rendered HTML", env=e
)
refused(git, "grep", "-q", "render with marked", "refs/loom/ledger")
refused(git, "grep", "-q", "the basis switched from pre to", "refs/loom/ledger")
assert git("status", "--porcelain") == ""

work = git("show", "refs/loom/work/REQ-1:REQ-1.md")
contains(work, "render with marked")
contains(work, "the basis switched from pre to")
contains(loom("show", "REQ-1", "thoughts"), "render with marked")
os.chdir(fw)
assert git("branch", "--show-current").strip() == "main"
assert not Path("records/REQ-1.md").exists()
contains(loom("show", "REQ-1", "design"), "the basis as Markdown")
