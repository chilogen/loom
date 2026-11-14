# Scenario: humans can still browse the ledger in .ledger/: it's a read-only snapshot, not in git, stating which commit it was exported from; edits are not posted and the next ./loom overwrites them; when the ledger changes only changed files are rewritten; if deleted it can be re-exported by hand
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom"
# Approved: quantuzo
from lib import *
import time

framework()
loom("new", "requirement", "readable page")
loom("new", "requirement", "opens offline")
f = next(Path(".ledger").rglob("*REQ-1*.md"))
assert not os.access(f, os.W_OK)
assert not git("status", "--porcelain", "--ignored=no", "--", ".ledger").strip()
assert any(
    git("rev-parse", "--short", "refs/loom/ledger").strip() in p.read_text()
    for p in Path(".ledger").glob("README*")
)
before = git("rev-parse", "refs/loom/ledger")
f.chmod(f.stat().st_mode | 0o200)
write(f, f.read_text().replace("status: wanted", "status: done"))
contains(loom("show", "REQ-1"), "status: wanted")
assert git("rev-parse", "refs/loom/ledger") == before
contains(f.read_text(), "status: wanted")
g = next(Path(".ledger").rglob("*REQ-2*.md"))
t1 = f.stat().st_mtime_ns
time.sleep(1.1)
loom("add", "REQ-2", "said", "text=must be viewable offline", "by=quantuzo")
contains(
    next(Path(".ledger").rglob("*REQ-2*.md")).read_text(), "must be viewable offline"
)
assert f.stat().st_mtime_ns == t1
shutil.rmtree(".ledger")
loom("ledger", "snapshot")
assert list(Path(".ledger").rglob("*REQ-1*.md"))
