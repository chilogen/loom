# Thoughts

The requirement listed three symptoms: wholesale imports, core's words hard-coded in the engine, one file holding eight things. They share one root cause: a word has more than one home, or where it's used can't reach its home. The design draft `design/engine-words.md` is written from that root cause, with one principle per symptom.

## Priority

1. Remove wholesale imports. Doesn't depend on how the design is settled; already done.
2. Give the design to a human to confirm, then turn it into scenarios for a human to approve.
3. Move practice words out of the engine, and split files by "one thing". Do both together: what's left in `deliverables.py`, `pipeline.py` and `fixes.py` after moving decides how to split.

## Practice words currently hard-coded in the engine

These are all of it, read through; check them off one by one while moving:

- To-dos: the whole `derived_next` function (tasks not yet split, to-fix not bundled, claimable, waiting on dependencies, thread ready to close, never in a build, has playtest logs); problem report triage and getting off the ground (`project/vision.md`, `project/tech-stack.md`) in `next_groups`; loop names `LOOP_NAMES`.
- Entry conditions: evidence for every FB of a fix task, and a destination for every FB before a build is triaged.
- Checks: acceptance criteria coverage, a closed thread still having unfinished tasks, task basis, the thread not finalized.
- Creating and resolving: task basis and feedback triage belong to humans (`new --from`, `resolve`).
- Content for the next handler: a task carries its thread's spec slice; the fix view at the end of `show`; template placeholder `from.list`.
- Commands: the whole of `report` and `snag send`; `checkpoint`'s reconciliation list; `history` listing a thread's tasks along with it.
- Claims and blocking: `claim` hard-codes `todo`, `doing` and the progress entry; blocking entries hard-code the task's `blocked`, `todo`.
- Config: the engine reads core's `stale_after_hours` and `agents_md_budget` by name, and branching's `main`.

## Approaches dropped

- Make derived to-dos declarations ("some status, without some kind of downstream"): every derivation rule would need a new field, ending in a query language. What declarations can't express goes into module code.
- Module code uses a new in-process interface: the existing hooks and module commands already work as "the engine asks at a moment, the module answers with output", and only by core using the same channel can the channel be shown to suffice.
- Using `grep` for thread in the engine source as acceptance: scenarios assert only behavior humans can see. Replaced by "swap out the whole practice, and commands work as usual".

## Unverified assumptions

- core is still always enabled. Whether the practice splits out of core is decided by "Loom builds Loom".
- How long until a claim counts as interrupted, and AGENTS.md's line budget, are ledger config, not practice; they stay where the engine can read them.

## Scenarios to put to a human for approval

- Swap the practice core declares for an entirely different vocabulary (no thread, task or build), and `new`, `set`, `add`, `resolve`, `claim`, `order`, `next`, `show`, `check`, `board`, `run` work as usual. Checks "Ledger words belong to the engine; practice words belong to the module that declares them".
- A project extension gives computed to-dos, entry conditions and content for the next handler with its own code, written the same way as core. Checks "core has no private channel".

The other two principles have no behavior humans can see, so one rule guards them: delivered when writing `import *` into `loom.py` or `loomkit/`. The rule's wording needs human confirmation.
