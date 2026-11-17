# Scenario: text written into a section stays in that section, plain level-2 headings included, and no new section appears; rewriting the section without them removes them; text carrying a section anchor is refused, naming it, and nothing is written; a section whose anchor the deliverable no longer owns (left by a module since removed) is not read, listed or written, and rewriting the section before it leaves it exactly as it was
# Checks: REQ-22 "A section of free text (design, scenarios, body) is written via ./loom write"; guards FIX-22
from lib import *
import shutil

framework()

# A project capability brings its own section to requirements: written the first time an entry is added.
m = Path("project/extensions/remarks")
m.mkdir(parents=True)
write(
    m / "module.toml",
    'name = "remarks"\nversion = "0.0.1"\nsummary = "remarks on requirements"\n\n'
    '[[entries]]\nkind = "requirement"\nname = "remark"\nlabel = "Remarks"\nanchor = "remarks"\n'
    'line = "- {date} {by}: {text}"\n',
)
loom("sync")
loom("new", "requirement", "readable page")


def sections():
    out = refused(loom, "show", "REQ-1", "nothing-here")
    return out.split("Available sections:", 1)[1].split(";", 1)[0].split()


before = sections()
listed = "- parry.py: a parry inside the window deflects.\n"

# A plain heading in the text stays in the section it was written to.
loom("write", "REQ-1", "scenarios", input=listed + "\n## Notes from the playtest\n- the parry window felt short\n")
shown = loom("show", "REQ-1", "scenarios")
contains(shown, "## Notes from the playtest")
contains(shown, "- the parry window felt short")
if sections() != before:
    fail(f"writing the section changed the deliverable's sections: {before} → {sections()}")

# A section anchor is the engine's syntax: text carrying one is refused, naming it, and nothing is written.
whole = loom("show", "REQ-1") + loom("show", "REQ-1", *before)
out = refused(loom, "write", "REQ-1", "scenarios", input=listed + "\n## Thoughts <!-- @thoughts -->\n- copied from the work record\n")
contains(out, "@thoughts")
if loom("show", "REQ-1") + loom("show", "REQ-1", *before) != whole:
    fail("a refused write changed the deliverable")

# Rewriting without the plain heading removes it.
loom("write", "REQ-1", "scenarios", input=listed)
absent(loom("show", "REQ-1", *before), "Notes from the playtest")


# The capability's section is written, then the capability is removed: the deliverable no longer owns that section.
loom("add", "REQ-1", "remark", "text=parry feels late", "by=quantuzo")
shutil.rmtree(m)
loom("sync")
ledger_file = next(
    n for n in git("ls-tree", "-r", "--name-only", "refs/loom/ledger").split() if "REQ-1-" in n
)


def orphan():
    stored = git("show", f"refs/loom/ledger:{ledger_file}")
    contains(stored, "## Remarks <!-- @remarks -->")
    return stored[stored.index("## Remarks <!-- @remarks -->"):]


kept = orphan()
contains(kept, "parry feels late")
shown = loom("show", "REQ-1", "scenarios")
absent(shown, "Remarks")
absent(shown, "parry feels late")
if sections() != before:
    fail(f"a section the deliverable doesn't own is listed: {before} → {sections()}")
refused(loom, "write", "REQ-1", "remarks", input="- rewritten\n")
loom("write", "REQ-1", "scenarios", input=listed + "- guard.py: a guard blocks the hit.\n")
contains(loom("show", "REQ-1", "scenarios"), "- guard.py: a guard blocks the hit.")
if orphan() != kept:
    fail(f"rewriting Scenarios changed the orphan section:\n{kept}\n---\n{orphan()}")
