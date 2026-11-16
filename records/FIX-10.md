---
id: FIX-10
title: An AI's file tools can rewrite the read-only ledger snapshot unstopped: the rules stop only status and gate-field changes
---
# FIX-10 An AI's file tools can rewrite the read-only ledger snapshot unstopped: the rules stop only status and gate-field changes: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-10 -->

## Thoughts <!-- @thoughts -->
- 2026-11-16 developer: Cause: REQ-21 made .ledger/ a read-only snapshot and reworded loom.ledger-cli to say so, but left its trigger and judge as they were before there was a snapshot: paths under pipeline/ only, firing only when a status or gate field changes or a deliverable with a status is created. The fix is in that same unit: its paths cover the whole snapshot (.ledger/**), and its judge stops any file-tool write whose path lies inside .ledger/, before looking at content; the workspace pipeline/ case (no ledger) keeps the old judgment, body edits allowed. Dropped: a separate snapshot-only unit — two units of one topic for one message, and FIX-11's guard names loom.ledger-cli as the unit that stops a hand-made deliverable in the snapshot. loom.entries-cli is unchanged: inside the snapshot it adds the pointer to ./loom add next to the block.

## Changes <!-- @changes -->
- core/rules/loom.ledger-cli.md: trigger paths .ledger/** and **/.ledger/** (was .ledger/pipeline/**), judge blocks every write or edit inside .ledger/, examples added for a body edit in the snapshot, a new file under .ledger/requirements/, and a body edit in a workspace pipeline/ (not stopped); title shortened to fit jitr's 80 characters. .jitr/loom regenerated (ledger-cli, the title list in rule-placement, pack version). Guard moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
- 2026-11-16 With the regenerated pack attached in an isolated JITR_HOME, jitr hook blocked (exit 2, unit loom/loom.ledger-cli, message naming ./loom write) an Edit of a snapshot deliverable's body, an Edit of its status, a whole-file Write, a Write of a new file without a status, a Write under .ledger/requirements/, and FIX-11's Write of a deliverable with a status; an Edit of README.md and a body Edit under a workspace pipeline/ passed, a status Edit there was still blocked. scenarios/run snapshot-edits-stopped framework-rules-delivered: both pass.
- 2026-11-16 All scenarios pass (`scenarios/run`, run by the program on entering done)
