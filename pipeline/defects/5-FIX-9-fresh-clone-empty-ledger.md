---
id: FIX-9
title: With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success
status: fixed
violates: REQ-21
at:
repro: In a repository whose loom.toml has [ledger] push = false and whose remote has refs/loom/ledger: git clone it, run ./loom setup (or any ./loom command). loomkit/ledger/branch.py ensure() skips the fetch because _online() is false, creates an 'init ledger' commit; ./loom next prints 'No to-dos', ./loom ledger sync prints 'Ledger synced' with nothing synced, ./loom check reports every Loom-Ledger pointer on main as outside the ledger. Observed 2026-11-16 on fresh clones of this repository with engine v0.0.8.
owner: developer
caused_by: REQ-21
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-16
about: [ledger, clone]
scenario_by: quantuzo
basis_guard: 386b5de4dbac6d40
merged: main@9f5892b52f2a
---

# FIX-9 With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-9), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
Judged (REQ-21, `design/two-histories.md`): the ledger is one shared history, and the ledger commit a pointer on main points to must be fetchable by everyone. Seen: when `loom.toml` has `[ledger] push = false`, the engine treats "don't push" as "don't talk to the remote at all". On a fresh clone whose remote has `refs/loom/ledger`, the first `./loom` command (including `./loom setup`) creates an empty ledger without saying so; `./loom next` reports "No to-dos"; `./loom ledger sync` prints "Ledger synced" though nothing was synced; only `./loom check` shows it (every `Loom-Ledger` pointer on main is outside the ledger).

Expected: `push = false` means only "don't write to the remote". With no ledger here and one on the remote, it is fetched; and `ledger sync` doesn't claim a sync that didn't happen.

Not in scope: keeping machines consistent after that first fetch while pushing is off — that is REQ-31.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- `scenarios/todo/fresh-clone-fetches-ledger.py`: a repository with `push = false` whose remote has a ledger; a fresh clone runs `./loom setup` and its ledger is the remote's — it shows the remote's requirement, `./loom next` lists it, `./loom check` is clean; a write made in the clone doesn't reach the remote; `./loom ledger sync` doesn't print "Ledger synced" and names `push = false`. Fails before the fix at the first check (the clone's ledger is a new empty one, not the remote's).

## Said <!-- @said -->
- 2026-11-16 setup相当于是初始化命令是吧，那也应该能拉取账本才对，这能一定程度上缓解第一次clone没有拉取tag和账本的问题 (quantuzo)
- 2026-11-16 好的先开这两个FIX，jitr的升级我会独立做完，然后再告诉你检查 (quantuzo)
