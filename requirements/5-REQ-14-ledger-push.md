---
id: REQ-14
title: Push the ledger to the remote so other machines see claims
status: done
priority: high
about: [ledger, claim]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-1, REQ-18]
created: 2026-11-12
updated: 2026-11-12
depends_on: [REQ-21]
basis_design: 74a9c90a468dbc02
basis_scenarios: b874638f8f1928cb
merged: main@6dbd3f13b853
---

# REQ-14 Push the ledger to the remote so other machines see claims

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12 (offline replay folded in here when REQ-18 was split)

Pushing the ledger to the remote, and the later one failing when two machines claim the same thing at once, are done by REQ-21. What's wanted here is what happens after being offline:

Current state: when the local machine writes the ledger a few times offline (or before syncing), the two sides diverge on sync; merging with git would bring in both claims of the same thing.

What's wanted: the local ledger may temporarily run ahead of the remote, and the remote doesn't diverge. Every ledger commit records the command that produced it (`Loom-Command`); on sync, local commits not yet pushed are re-run in order by their recorded commands on the remote's latest state, keeping the original author and time. Those that fail to re-run (the claim already taken by someone else, the basis of a judgment already changed) aren't posted, and the person who made that write is told.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 现在req18是不是太大了，需不需要拆分需求实现呢？还是你有信心能在一个需求中做完 (quantuzo)
- 2026-11-12 拆吧，听你的，另外各个需求的设计确认和场景批准我现在直接同意，你不要问我了 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md`: in "The ledger is nobody's branch, written only by `./loom`", the paragraph "the local ledger may temporarily run ahead of the remote", and in the last paragraph of its why, "re-run the command on the latest state, rather than applying a patch or merging with git".

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
`scenarios/todo/`:
- `ledger-offline-replay.sh`: two machines each write several times offline, once racing for the same claim; after sync the remote is a straight line, the different requirements from both sides are there with authors and times unchanged, and the losing claim isn't posted and the person is told; ledger commits record `Loom-Command`.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
