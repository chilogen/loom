---
id: FIX-23
title: Landing a deliverable that changes the rules pack silently turns off all of Loom's rules in the main checkout: the squash rewrites .jitr/loom by git, nothing runs jitr pack update there, and jitr drops the whole pack on the hash mismatch
status: fixed
violates: REQ-1
at: design/project.md 'Rules that hold on both sides exist only once' (rules assembled by ./loom sync are delivered by jitr); scenario framework-rules-delivered.py checks REQ-1 this way
repro: In the main checkout with ./loom setup done (jitr pack list: loom ok), land any requirement or defect whose branch changes .jitr/loom (e.g. REQ-28 at 2026-11-17 02:03:38 +0800 changed pack.yaml version 87ecb6051963 -> 4695f82a4c15). Then jitr pack list shows 'loom ... units=0 modified', jitr check says '包 loom 已被修改或缺失，运行 jitr pack update loom', and every hook event logs that error in ~/.local/state/jit-rules/errors.jsonl; the jitr journal shows the main checkout's PreToolUse events going from 21 loom units considered to 0 at 2026-11-16T18:03:42Z, 4 s after REQ-28 landed, and staying 0 through FIX-12/13/19 and REQ-38 (three writes to harness memory today got no loom.harness-memory inject, while the same rule did inject on 2026-11-16T08:40Z). ./loom upgrade and ./loom sync in the main checkout don't repair it: sync calls jitr_refresh only when sync itself rewrote the pack, and after a landing the files already match. Only ./loom setup (jitr_setup -> jitr_refresh) does. Expected per REQ-1: once ./loom setup attached the pack, Loom's rules keep being delivered in the main checkout after landings, as framework-rules-delivered.py shows for a fresh setup.
owner: developer
caused_by: FIX-11
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: 5c75e52dd64182e4
merged: main@a6606d1b8dea
---

# FIX-23 Landing a deliverable that changes the rules pack silently turns off all of Loom's rules in the main checkout: the squash rewrites .jitr/loom by git, nothing runs jitr pack update there, and jitr drops the whole pack on the hash mismatch

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixing → fixed; dropped. status=fixing is the first step of the fix; where a practice puts a gate on it, it's refused until a human judged. Claiming only records who (owner), while open or fixing.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-23), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
jitr pins a rules pack by one hash over its directory, recorded in that checkout's `.jitr/jitr.lock` (jit-rules internal/profile/resolve.go collectPacks: `pack.Hash(dir) != locked.Hash` → the whole pack is skipped with "包 loom 已被修改或缺失"). The lock is gitignored (core's gitignore: "this machine's jitr state"), so each checkout has its own. A branch that changes a rule runs `./loom sync` in its workspace, which rewrites `.jitr/loom` and re-pins the workspace's lock; landing (loomkit/ledger/merge.py `land`) brings the new `.jitr/loom` into the main checkout by git, but not the lock, which is deleted with the workspace. The main checkout's lock still holds the old hash, nothing re-pins it there (sync sees its files already match), and from that moment every Loom rule (core and loom-dev) is off for every session in the main checkout, with no message to the Agent; only `jitr pack list`/`jitr check` show it, and only `./loom setup` repairs it.

framework-rules-delivered.py and workspace-rules-delivered.py check only a freshly set-up repository; no scenario lands a rule change and then asks whether rules are still delivered in the main checkout.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- landed-rules-delivered.py: after a requirement that changes a rule lands, the main checkout's jitr reports the rules pack ok and blocks with the changed rule's new wording, with no setup or jitr command run there after landing.

## Said <!-- @said -->
- 2026-11-17 Fix: commit the lock. Remove .jitr/jitr.lock from .gitignore; the lock travels with the rule change and lands with it, so main's lock matches main's pack and no setup or re-verification is needed. A conflict on the lock when two branches both change rules is correct: the second one must re-verify the combined pack. (quantuzo)
- 2026-11-17 Guard approved; proceed: commit profile (source: loom) and a cleaned lock, setup only registers (already registered = success) and confirms once the first time, sync keeps its refresh, caused_by honestly. jit-rules drops the lock timestamps separately (a693656): commit a lock written by the new jitr, no hand edits. (quantuzo)
