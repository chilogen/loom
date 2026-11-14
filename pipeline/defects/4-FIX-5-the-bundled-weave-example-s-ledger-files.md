---
id: FIX-5
title: The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing
status: fixed
violates: REQ-18
at: design/two-histories.md 'What follows': sorting is decided by the number at the front of the file name
repro: ./loom check in the example project scenarios/run builds ($EXAMPLE) → 7 errors 'file name should start with 5-THREAD-1' …; expected clean. scenarios/fresh-game.sh doesn't see it: it checks modules/weave/examples directly, which has no loom.toml, so check reports '0 deliverables, 0 errors'
owner: developer
caused_by: unknown
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [ledger, scenario]
scenario_by: quantuzo
basis_guard: f4497fe9d0de68d2
merged: main@71334bda0b9d
---

# FIX-5 The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-5), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
The example ledger under `modules/weave/examples/pipeline/` still uses file names without the number prefix (`TASK-1-dash-move.md`). In a project built from it, `./loom check` reports 7 errors ("file name should start with 5-THREAD-1", …), so the examples the framework ships don't pass its own check.

`scenarios/fresh-game.sh` is meant to catch this ("the examples pass check") and doesn't: it runs check with `--root modules/weave/examples`, a directory with no `loom.toml`, so no kind is known and check reports "0 deliverables, 0 errors". The scenario has to check the example project that `scenarios/run` builds (`$EXAMPLE`), and the example files have to be renamed.

Raised by quantuzo, 2026-11-14: "内置的weave示例账本还是用旧的编号文件导致场景检查失败，之前的场景检查脚本有bug，导致这个问题一直没有暴露"

Depends on FIX-4 only for which number each example file gets (the example has `triaged` and `done` deliverables).

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/example-checks-clean.py: the example project `scenarios/run` builds passes `./loom check` with 0 errors, and a number-less example file name is reported, so the scenario can't pass while checking zero deliverables (fails before the fix)

