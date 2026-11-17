# Scenario: core declares fixing on every defect, but only a practice's gate makes it a required step: in a project whose practice puts no gate on defects, a defect may go straight from open to fixed, or through fixing
# Checks: REQ-37 Design 1 (fixing is declared by core; whether it is required stays with the practice)
# Approved: quantuzo
from lib import *
import re

t = Path("loom.toml")
t.write_text(re.sub(r"^modules\s*=.*$", "modules = []", t.read_text(), flags=re.M))
m = Path("project/extensions/desk")
(m / "templates").mkdir(parents=True)
(m / "module.toml").write_text(
    """name = "desk"
version = "0.0.1"
summary = "a practice with no gate on defects: notes are signed off by a human"

[who]
desk = "desk"

[[kinds]]
name = "note"
prefix = "NOTE"
dir = "desk/notes"
template = "templates/note.md"
loop = "desk"
statuses = ["draft", "signed"]
terminal = ["signed"]
done = "signed"

[[gates]]
id = "sign"
name = "Sign off"
kind = "note"
from = "draft"
to = ["signed"]
fields = ["signed_by"]
question = "Is this note right?"
basis = ["@text"]
"""
)
(m / "templates/note.md").write_text(
    """---
id: {{id}}
title: {{title}}
status: draft
owner:
signed_by:
from: {{from}}
created: {{date}}
updated: {{date}}
---
# {{title}}

## Body <!-- @text -->
"""
)
loom("sync")
loom("new", "note", "opening hours")
loom("write", "NOTE-1", "text", input="Open from nine to five.")
loom("set", "NOTE-1", "status=signed", "signed_by=amy", env={"LOOM_GATE_BY": "amy"})
for title in ("hours shown wrong", "hours missing on Sunday"):
    loom("new", "defect", title, "--set", "violates=NOTE-1", "--set", "repro=open the page → expected nine to five, saw otherwise")
for id in ("FIX-1", "FIX-2"):
    loom("write", id, "guard", input="- the hours check fails before the fix\n")
loom("set", "FIX-1", "status=fixed", "caused_by=NOTE-1")
contains(loom("show", "FIX-1"), "status: fixed")
loom("set", "FIX-2", "status=fixing")
contains(loom("show", "FIX-2"), "status: fixing")
loom("set", "FIX-2", "status=fixed", "caused_by=NOTE-1")
contains(loom("show", "FIX-2"), "status: fixed")
