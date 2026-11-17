# Scenario: a project with only core enabled has no practice, and commands work as usual; then enable another practice (manuscripts, editorial desk, to press, written as a project extension), every ./loom command works as usual, and there are no requirements, design or scenario cards anywhere
# Checks: design/project.md "core is the ledger's module; the practice is a module the project enables"; design/engine-words.md "Ledger words belong to the engine; practice words belong to the module that declares them"
from lib import *
import re
import re
from pathlib import Path

t = Path("loom.toml")
t.write_text(
    re.sub(
        r"^modules\s*=.*$", "modules = []", t.read_text(encoding="utf-8"), flags=re.M
    ),
    encoding="utf-8",
)
loom("sync")
loom("check")
refused(loom, "new", "requirement", "parry")
words = r"requirement|\bREQ\b|REQ-|Confirm design|Approve scenarios|design_by|scenarios_by|game-dev"
for args in (
    ("-h",),
    ("next",),
    ("next", "human"),
    ("board",),
    ("modules",),
    ("checkpoint",),
):
    loom(*args)
for args in (("-h",), ("next",), ("next", "human"), ("board",), ("checkpoint",)):
    assert not re.search(words, loom(*args))
Path("project/extensions/desk/templates").mkdir(parents=True)
Path("project/extensions/desk/agents").mkdir()
from pathlib import Path

m = Path("project/extensions/desk")
(m / "module.toml").write_text(
    """name = "desk"
version = "0.0.1"
summary = "another practice: manuscripts go through editing, proofreading and press"

[who]
desk = "editorial desk"

[[kinds]]
name = "piece"
prefix = "PIECE"
dir = "desk/pieces"
template = "templates/piece.md"
loop = "desk"
statuses = ["draft", "editing", "proofed", "printed", "spiked"]
terminal = ["printed", "spiked"]
done = "printed"
claim = { from = "draft", to = "editing", log = "note" }
required_sections = { proofed = ["@text"] }

[[entries]]
kind = "piece"
name = "note"
label = "Notes"
anchor = "notes"
line = "- {date} {by}: {text}"

[[entries]]
kind = "piece"
name = "query"
label = "Queries"
anchor = "questions"
prefix = "QY"
line = "- [ ] {id} {text}[? (blocking {from})]"
routed = true
blocks = { status = "draft", restore = "editing" }

[[gates]]
id = "print"
name = "To press"
kind = "piece"
from = "proofed"
to = ["printed"]
fields = ["signed_by"]
question = "Ready to go to press?"
basis = ["@text"]

[[inbox]]
who = "desk"
title = "Manuscripts to edit"
kind = "piece"
statuses = ["draft"]
role = "editor"
""",
    encoding="utf-8",
)
(m / "templates/piece.md").write_text(
    """---
id: {{id}}
title: {{title}}
status: draft
owner:
signed_by:
blocked_reason:
depends_on: []
from: {{from}}
created: {{date}}
updated: {{date}}
---
# {{title}}

## Body <!-- @text -->

## Notes <!-- @notes -->

## Questions <!-- @questions -->
""",
    encoding="utf-8",
)
(m / "agents/editor.md").write_text(
    "---\nname: loom-editor\ndescription: Edit manuscripts\n---\nGet manuscripts ready for proofreading.\n",
    encoding="utf-8",
)
loom("sync")
contains(loom("new", "piece", "front page"), "PIECE-1")
loom("new", "piece", "supplement", "--set", "depends_on=PIECE-1")
contains(loom("next"), "editorial desk")
contains(loom("next", "desk"), "PIECE-1")
refused(loom, "next", "dev")
token = jget(loom("order", "PIECE-1", "--as", "editor"), "token")
contains(loom("show", "PIECE-1"), "status: editing")
contains(refused(loom, "claim", "PIECE-2", "--as", "amy"), "dependencies unfinished")
contains(
    loom("add", "PIECE-1", "note", "text=reworked the lede", env={"LOOM_ORDER": token}),
    "editor",
)
contains(
    loom("add", "PIECE-1", "query", "text=are the numbers right", "from=PIECE-1"),
    "PIECE-1 → draft",
)
contains(loom("resolve", "PIECE-1#QY-1", "yes"), "PIECE-1 → editing")
contains(refused(loom, "set", "PIECE-1", "status=proofed"), "Body")
loom("write", "PIECE-1", "text", input="No news today.", env={"LOOM_ORDER": token})
loom("set", "PIECE-1", "status=proofed")
assert re.search("To press.*Ready to go to press", loom("next", "human"))
contains(refused(loom, "set", "PIECE-1", "status=printed"), "signed_by")
loom("set", "PIECE-1", "status=printed", "signed_by=amy", env={"LOOM_GATE_BY": "amy"})
loom("claim", "PIECE-2", "--as", "amy")
contains(loom("board"), "PIECE")
contains(loom("history", "PIECE-1"), "by proxy")
contains(loom("checkpoint"), "PIECE-1")
loom("check")
loom("new", "piece", "editorial")
contains(loom("next", "desk"), "PIECE-3")
assert jget(loom("order", "PIECE-3", "--as", "editor"), "token")
contains(loom("show", "PIECE-3"), "status: editing")
for args in (
    ("-h",),
    ("next",),
    ("next", "human"),
    ("board",),
    ("checkpoint",),
    ("add", "PIECE-2"),
    ("show", "PIECE-2"),
    ("show", "PIECE-2", "text", "notes", "questions"),
):
    assert not re.search(words, loom(*args))
