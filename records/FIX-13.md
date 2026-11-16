---
id: FIX-13
title: The shell rule that keeps ledger edits on ./loom covers only pipeline/: sed -i or a redirect into another snapshot directory such as .ledger/requirements/ isn't stopped
---
# FIX-13 The shell rule that keeps ledger edits on ./loom covers only pipeline/: sed -i or a redirect into another snapshot directory such as .ledger/requirements/ isn't stopped: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-13 -->

## Thoughts <!-- @thoughts -->
- 2026-11-17 developer: Cause: loom.ledger-shell's patterns all required pipeline/ right after the optional .ledger/ prefix, written before REQ-21 made the whole of .ledger/ a read-only snapshot. Fix: the path part is now '.ledger/ anywhere in the path, or a bare pipeline/' in every pattern, so any snapshot directory is covered and the workspace pipeline/ case stays as it was. A second cause showed under the guard: for 'echo x | tee <snapshot>' jitr sees a shell write with unknown content; loom.ledger-cli (same topic, ranked first) matched it and, content being unknown, only injected, so the shell unit's block never applied. ledger-cli's judge now leaves shell events to ledger-shell: file tools are its job, the shell is ledger-shell's. Dropped: giving ledger-shell its own topic, which would deliver both units on every shell write into the snapshot.

## Changes <!-- @changes -->
- core/rules/loom.ledger-shell.md: every pattern matches a path containing .ledger/ (any directory, relative or absolute) or a bare pipeline/; body says the whole snapshot isn't changed with the shell; hit examples for sed -i and >> under .ledger/requirements/ and a Python write to .ledger/BOARD.md, miss example for copying a requirement out. core/rules/loom.ledger-cli.md: judge misses shell events. .jitr/loom regenerated (both units, pack version). Guard moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
- 2026-11-17 scenarios/run snapshot-shell-writes-stopped snapshot-edits-stopped fresh-game example-checks-clean framework-rules-delivered reminder-when-named framework-own-engine: all pass (before the ledger-cli change, the guard still failed on the five tee cases only).
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)
