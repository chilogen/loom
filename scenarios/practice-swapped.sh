# Scenario: a project with only core enabled has no practice, and commands work as usual; then enable another practice (manuscripts, editorial desk, to press, written as a project extension), every ./loom command works as usual, and there are no threads, tasks or builds anywhere
# Checks: design/project.md "core is the ledger's module; the practice is a module the project enables"; design/engine-words.md "Ledger words belong to the engine; practice words belong to the module that declares them"
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
words='thread|THREAD|\btask\b|TASK|\bbuild\b|BUILD|\bfeedback\b'
# Start with no practice enabled: only core
python3 - <<'PY'
import re
from pathlib import Path
t = Path("loom.toml")
t.write_text(re.sub(r"^modules\s*=.*$", "modules = []", t.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
PY
./loom sync >/dev/null || fail "sync failed with only core enabled"
./loom check >/dev/null || { ./loom check; fail "check fails with only core enabled"; }
./loom new thread "parry" >/dev/null 2>&1 && fail "no practice enabled, yet a thread can still be created"
for c in "-h" "next" "next human" "board" "modules" "checkpoint"; do
  ./loom $c >/dev/null 2>&1 || fail "with only core enabled, ./loom $c fails to run"
done
for c in "-h" "next" "next human" "board" "checkpoint"; do
  ./loom $c 2>&1 | grep -E "$words" && fail "with only core enabled, the output of ./loom $c contains words from the game-making practice"
done

# Then write another practice as a project extension: kinds, entries, gates, to-dos are all its own words
mkdir -p project/extensions/desk/templates project/extensions/desk/agents
python3 - <<'PY'
from pathlib import Path
m = Path("project/extensions/desk")
(m / "module.toml").write_text('''name = "desk"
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
''', encoding="utf-8")
(m / "templates/piece.md").write_text('''---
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
''', encoding="utf-8")
(m / "agents/editor.md").write_text("---\nname: loom-editor\ndescription: Edit manuscripts\n---\nGet manuscripts ready for proofreading.\n", encoding="utf-8")
PY
./loom sync >/dev/null || fail "sync failed after swapping the practice"

./loom new piece "front page" | grep -q "PIECE-0001" || fail "can't create a manuscript"
./loom new piece "supplement" --set depends_on=PIECE-0001 >/dev/null || fail "can't create a manuscript with a dependency"
./loom next | grep -q "editorial desk" || fail "next didn't group by the loops the new practice declares"
./loom next desk | grep -q "PIECE-0001" || fail "no manuscript waiting to be edited in the to-dos"
./loom next production >/dev/null 2>&1 && fail "next still knows the loops of the old practice"

order=$(./loom order PIECE-0001 --as editor) || fail "can't take the manuscript's order"
token=$(echo "$order" | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
./loom show PIECE-0001 | grep -q "status: editing" || fail "taking the order didn't claim the manuscript into the declared status"
./loom claim PIECE-0002 --as amy 2>&1 | grep -q "dependencies unfinished" || fail "a manuscript with unfinished dependencies was claimed"
LOOM_ORDER=$token ./loom add PIECE-0001 note text="reworked the lede" | grep -q "editor" || fail "the order's identity wasn't recorded in the note"

./loom add PIECE-0001 query text="are the numbers right" from=PIECE-0001 | grep -q "PIECE-0001 → draft" || fail "a query that blocks the manuscript didn't put it back to the declared status"
./loom resolve PIECE-0001#QY-1 "yes" | grep -q "PIECE-0001 → editing" || fail "the manuscript didn't recover after the query was resolved"

./loom set PIECE-0001 status=proofed 2>&1 | grep -q "Body" || fail "a manuscript without a body was marked proofed"
python3 - <<'PY'
from pathlib import Path
f = next(Path(".ledger/desk/pieces").glob("*-PIECE-0001*.md"))
f.write_text(f.read_text(encoding="utf-8").replace("<!-- @text -->\n", "<!-- @text -->\nNo news today.\n"), encoding="utf-8")
PY
./loom set PIECE-0001 status=proofed >/dev/null || fail "a manuscript with a body can't be marked proofed"
./loom next human | grep -q "To press.*Ready to go to press" || fail "the to-press gate isn't in the list waiting on a human"
./loom set PIECE-0001 status=printed 2>&1 | grep -q "signed_by" || fail "a manuscript nobody signed went to press"
LOOM_GATE_BY=amy ./loom set PIECE-0001 status=printed signed_by=amy >/dev/null || fail "a manuscript a human signed can't go to press"
./loom claim PIECE-0002 --as amy >/dev/null || fail "after its dependency went to press, the next manuscript still can't be claimed"

./loom board | grep -q "PIECE" || fail "no manuscripts on the board"
./loom history PIECE-0001 | grep -q "by proxy" || fail "the timeline didn't record the provenance of the to-press judgment"
./loom checkpoint | grep -q "PIECE-0001" || fail "the wrap-up reconciliation didn't list the manuscript written"
./loom check >/dev/null || { ./loom check; fail "check fails after swapping the practice"; }
./loom new piece "editorial" >/dev/null
LOOM_RUN=true ./loom run | grep -q "PIECE-0003 handed to editor" || fail "the driver didn't dispatch the manuscript waiting to be edited"
for c in "-h" "next" "next human" "board" "checkpoint" "add PIECE-0002" "show PIECE-0002"; do
  ./loom $c 2>&1 | grep -E "$words" && fail "the output of ./loom $c contains words from the game-making practice"
done
exit 0
