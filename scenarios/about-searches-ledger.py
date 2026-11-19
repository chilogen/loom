# Scenario: ./loom about accepts several search words, ranks deliverables by distinct-word coverage and the fields matched rather than repeated occurrences, explains the matches, finds finished work and text without spaces, and leaves the no-argument concept list intact; it searches the canonical ledger's shared statement of work, not its exported snapshot, source files or work records
# Checks: REQ-44 Design 1-3 and 5 (one search API; the shared ledger corpus; weighted multi-keyword coverage; bounded lexical search)
from lib import *
import re


# The best result covers every query unit across high-signal ledger fields.
loom("new", "requirement", "Downstream snag outcome", "--set", "about=snag,feedback")
loom("write", "REQ-1", "want", input="A repairresult from upstream reaches the downstream project.\n")
loom("add", "REQ-1", "said", "text=The upstream closure must sync back.", "by=quantuzo")
loom("add", "REQ-1", "question", "id=Q-1", "text=Is the dedupechain visible?")
loom("write", "REQ-1", "design", input="The resolutiontrail stays connected.\n")
loom("write", "REQ-1", "scenarios", input="- upgradeproof.py: a versionnotice closes the loop.\n")

# These partial matches must not outrank coverage of the whole query, even when
# one word is repeated many times.
loom("new", "requirement", "Sync settings to the cloud", "--set", "about=settings")
loom("write", "REQ-2", "want", input="Sync the settings.\n")
loom("new", "requirement", "Snag styling", "--set", "about=appearance")
loom("write", "REQ-3", "want", input=("snag " * 20) + "\n")

quoted = loom("about", "downstream snag repairresult sync")
separate = loom("about", "downstream", "snag", "repairresult", "sync")
if quoted != separate:
    fail(f"quoted and separate search words disagree:\n{quoted}\n---\n{separate}")
if not (quoted.index("REQ-1") < quoted.index("REQ-2")):
    fail(f"the result covering the query did not rank ahead of a partial match:\n{quoted}")
for field in ("about", "title", "Wanted", "Said"):
    contains(quoted, field)
for unit in ("downstream", "snag", "repairresult", "sync"):
    contains(quoted.lower(), unit)

# Every declared ledger section is searchable, while a dropped result remains
# discoverable and says that it is dropped.
for marker in ("dedupechain", "resolutiontrail", "versionnotice"):
    contains(loom("about", marker), "REQ-1")
loom("new", "requirement", "下游修复后的结果能够同步回来")
loom("set", "REQ-4", "status=dropped", "decided_by=quantuzo", env={"LOOM_GATE_BY": "quantuzo"})
out = loom("about", "下游修复同步")
contains(out, "REQ-4")
contains(out, "dropped")

# Exact concepts still work, and no argument still lists their counts.
contains(loom("about", "feedback"), "REQ-1")
concepts = loom("about")
assert re.search(r"feedback\s+1", concepts), concepts

# Similar-looking text outside the canonical ledger is not part of the corpus.
write("source-note.txt", "sourceonlyneedle\n")
Path("records").mkdir(exist_ok=True)
write("records/REQ-1.md", "recordonlyneedle\n")
snapshot = next(Path(".ledger/requirements").glob("*REQ-1-*.md"))
snapshot.chmod(snapshot.stat().st_mode | 0o200)
write(snapshot, snapshot.read_text() + "\nsnapshotonlyneedle\n")
for marker in ("sourceonlyneedle", "recordonlyneedle", "snapshotonlyneedle"):
    out = loom("about", marker)
    absent(out, "REQ-")
    contains(out.lower(), "no plausible match")
