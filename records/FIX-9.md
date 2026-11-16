---
id: FIX-9
title: With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success
---
# FIX-9 With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-9 -->

## Changes <!-- @changes -->
- push = false now only stops writes to the remote: Ledger._has_remote() split out of _online(); ensure() and refresh() fetch the remote's ledger when none exists here regardless of push; ledger sync with push = false says it did not sync and names push = false instead of printing Ledger synced (loomkit/ledger/branch.py, loomkit/commands/ledger.py). Guard moved to scenarios/fresh-clone-fetches-ledger.py.

## Results <!-- @results -->
- 2026-11-16 scenarios/run fresh-clone-fetches-ledger: PASS (workspace source, TMPDIR on a symlink-free path)
- 2026-11-16 All scenarios pass (`scenarios/run`, run by the program on entering done)
