---
id: FIX-23
title: Landing a deliverable that changes the rules pack silently turns off all of Loom's rules in the main checkout: the squash rewrites .jitr/loom by git, nothing runs jitr pack update there, and jitr drops the whole pack on the hash mismatch
status: open
violates: REQ-1
at: design/project.md 'Rules that hold on both sides exist only once' (rules assembled by ./loom sync are delivered by jitr); scenario framework-rules-delivered.py checks REQ-1 this way
repro: In the main checkout with ./loom setup done (jitr pack list: loom ok), land any requirement or defect whose branch changes .jitr/loom (e.g. REQ-28 at 2026-11-17 02:03:38 +0800 changed pack.yaml version 87ecb6051963 -> 4695f82a4c15). Then jitr pack list shows 'loom ... units=0 modified', jitr check says '包 loom 已被修改或缺失，运行 jitr pack update loom', and every hook event logs that error in ~/.local/state/jit-rules/errors.jsonl; the jitr journal shows the main checkout's PreToolUse events going from 21 loom units considered to 0 at 2026-11-16T18:03:42Z, 4 s after REQ-28 landed, and staying 0 through FIX-12/13/19 and REQ-38 (three writes to harness memory today got no loom.harness-memory inject, while the same rule did inject on 2026-11-16T08:40Z). ./loom upgrade and ./loom sync in the main checkout don't repair it: sync calls jitr_refresh only when sync itself rewrote the pack, and after a landing the files already match. Only ./loom setup (jitr_setup -> jitr_refresh) does. Expected per REQ-1: once ./loom setup attached the pack, Loom's rules keep being delivered in the main checkout after landings, as framework-rules-delivered.py shows for a fresh setup.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-23 Landing a deliverable that changes the rules pack silently turns off all of Loom's rules in the main checkout: the squash rewrites .jitr/loom by git, nothing runs jitr pack update there, and jitr drops the whole pack on the hash mismatch

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixing → fixed; dropped. status=fixing is the first step of the fix; where a practice puts a gate on it, it's refused until a human judged. Claiming only records who (owner), while open or fixing.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-23), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
jitr pins a rules pack by one hash over its whole directory (jit-rules internal/profile/resolve.go collectPacks: `pack.Hash(dir) != locked.Hash` → the pack is skipped with "包 loom 已被修改或缺失"). Loom re-pins only in `jitr_refresh` (loomkit/assembly/rules.py), which runs from `./loom setup`, from `enter`/`order` in a workspace, and from `sync` only when sync itself rewrote `.jitr/loom`. Landing (loomkit/ledger/merge.py `land`) squashes the branch into the main checkout with `git merge --squash`, so the main checkout's `.jitr/loom` changes by git and nothing re-pins its profile. From that moment every Loom rule (core and loom-dev, 21 units) is off for every session in the main checkout, without any message to the Agent; only `jitr status`/`jitr check` show it. Workspaces are not affected today (enter/order re-pin them), but would be after any rebase not done through `./loom enter`.

framework-rules-delivered.py and workspace-rules-delivered.py check only a freshly set-up repository; no scenario lands a change to the rules pack and then asks whether rules are still delivered in the main checkout.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
