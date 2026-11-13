---
id: REQ-17
title: checkpoint doesn't write empty commits to the ledger; it only reminds when something may have been missed
---
# REQ-17 checkpoint doesn't write empty commits to the ledger; it only reminds when something may have been missed: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-17 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-13 developer: The reminder scenario drives the real path: ./loom setup registers the project's jitr profile (in the run's own JITR_HOME), and each turn's end is a Claude Code Stop payload piped to 'jitr hook --harness claude-code', whose last_assistant_message is what the content trigger sees (checked by hand); each event gets its own session_id so jitr's once-per-turn suppression doesn't mask a result. It needs jitr installed and fails saying so otherwise.
- 2026-11-13 developer: Open questions answered by accepting the recommendations: the reminder scenario may depend on jitr (framework-own-engine.sh already does); past checkpoint commits stay on the ledger and ./loom history keeps hiding them (corrections are written again, not rolled back); when a session is known it alone defines this session, no author filter; the named-target-only wording stays untested (told, not enforced).
- 2026-11-13 developer: jitr rejects unit titles over 80 characters, which made pack add fail silently in setup and the reminder scenario caught it; the title was shortened.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- ./loom checkpoint is read-only: it no longer records an empty checkpoint commit on the ledger (Ledger.mark is gone); 'this session' is the ledger commits whose Loom-Session is the current session, with no session known this author's last 12 hours; running it twice gives the same answer. Old checkpoint commits stay on the ledger and ./loom history keeps hiding them.
- Rule loom.checkpoint fires at the end of a turn only when the AI's last reply names a deliverable that exists: a content trigger for ID-shaped words, then a python3 judge that asks ./loom show for each; chat and ID-shaped words that aren't deliverables get no reminder. Its text, checkpoint's text and loom-dev's reconcile now say: write only to a named deliverable, one command per deliverable per turn, nothing without a named target, new requirements only when the human asks.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-13 scenarios/run: all 34 pass, including checkpoint-reads-only and reminder-when-named (moved up from scenarios/todo/); ./loom check and ./loom sync --check (workspace engine) clean.
- 2026-11-13 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

