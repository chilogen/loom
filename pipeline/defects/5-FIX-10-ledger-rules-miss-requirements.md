---
id: FIX-10
title: An AI's file tools can rewrite the read-only ledger snapshot unstopped: the rules stop only status and gate-field changes
status: fixed
violates: REQ-21
at:
repro: In a project with a ledger and the loom rules pack attached, use the edit or write tool on the body of a deliverable under .ledger/ (e.g. a section of .ledger/pipeline/threads/THREAD-1-*.md, or in this repository .ledger/requirements/<REQ>.md). The snapshot files are r--r--r-- but their directories are writable, and these tools replace the file by rename, so the write succeeds; core/rules/loom.ledger-cli.md and loom.entries-cli.md fire only for status, gate-field and entry changes under .ledger/pipeline/**, so nothing is delivered. The edit is not posted and the next export overwrites it. Observed 2026-11-16: the Wanted section of REQ-31 was written into the snapshot with the Edit tool and lost.
owner: developer
caused_by: REQ-21
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-16
about: [ledger, rule]
scenario_by: quantuzo
basis_guard: 784f9f511bbd6761
merged: main@e02f0721f185
---

# FIX-10 The rules that keep ledger writes on ./loom don't cover the framework repository's requirements, so editing the read-only snapshot is never stopped

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-10), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
Judged (REQ-21, `design/two-histories.md`): `./loom` is the only path that writes the ledger; `.ledger/` is a read-only snapshot whose edits aren't posted and are overwritten by the next export. Seen: an AI's edit and write tools change snapshot files without being stopped. The files are read-only but their directories aren't, and these tools replace a file by rename; the rules that guard the ledger (`loom.ledger-cli`, `loom.entries-cli`) fire only for status, gate-field and entry changes under `.ledger/pipeline/**`, so a body edit — or any edit under another snapshot directory such as this repository's `.ledger/requirements/` — passes in silence. The AI believes it posted; the text is lost at the next export.

Expected: an attempt to write any file of the snapshot with file tools is stopped before it happens and pointed to `./loom write`.

Related, not this defect: in this repository the loom rules pack isn't attached to jitr at all — the committed `.jitr/profile.yaml` lists only the builtin pack, and `jitr pack add` refuses the pack because some units' own examples fail (`loom-dev.design-doc`, `loom-dev.from-scratch`, `loom.conventions`, `loom.gate-human`, with jitr built from jit-rules 261ce03). That is REQ-13; until it lands, this fix protects game repositories but not this one.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- `scenarios/todo/snapshot-edits-stopped.py`: in a game repository with the rules pack attached, a PreToolUse event for Edit or Write on a snapshot file is blocked with a message naming `./loom write` — a body edit, a status edit, a whole-file write, and a new file in the snapshot; an edit to `README.md` is not blocked. Needs a jitr that knows the `stop` event (the installed d9be187 doesn't; run with one built from jit-rules 261ce03). Fails before the fix at the first check: the body edit isn't blocked (the status edit already is).

## Said <!-- @said -->
- 2026-11-16 另外你为什么刚刚写了只读ledger，是skill没有写明白吗 (quantuzo)
- 2026-11-16 好的先开这两个FIX，jitr的升级我会独立做完，然后再告诉你检查 (quantuzo)
