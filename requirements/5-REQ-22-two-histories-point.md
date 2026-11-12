---
id: REQ-22
title: The two histories point at each other: the work record travels with the branch, and when done it is squashed into one commit on main that points back to the ledger
status: done
priority: high
about: [ledger, provenance, session]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-18]
created: 2026-11-12
updated: 2026-11-12
depends_on: [REQ-21]
basis_design: de115130133e7747
basis_scenarios: 5f651fbb900cd5b4
merged: main@68899c861a51
---

# REQ-22 The two histories point at each other: the work record travels with the branch, and when done it is squashed into one commit on main that points back to the ledger

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12 (split out of REQ-18)

Current state: one thing's thoughts, changes and results are written in the ledger, interleaved with everyone's claims and judgments, yet separated from the code they explain. Agents commit many times on feature branches, and humans want to fixup/squash, but rewriting shared history doesn't work when several people collaborate. Blame lands on a commit with only `[REQ-xxxx]`, and jumping to the ledger shows only how the requirement looks now, not how it looked then.

What's wanted:
- Thoughts, changes, results and left undone are the work record: a file on the executor's branch, one per deliverable, reviewed with the code and merged into main with it. Whether an entry is recorded in the ledger or the work record is declared by the practice. A section of free text (design, scenarios, body) is written via `./loom write`.
- When a requirement is done, its branch is squashed into one `[REQ-x]` commit on main, carrying `Loom-Id`, `Loom-Ledger` (the ledger commit at the moment of merging, already pushed to the remote) and `Loom-Session` (every session in the ledger that handled it); the branch is deleted; the ledger in turn records this commit on main. Commit as often as you like on the branch; nobody's history gets rewritten.
- `./loom check` verifies every pointer on main is in the ledger's history.
- In the game-making practice, tasks merging into the thread carry the same set of pointers.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md`:
- "The ledger records only facts others need to see right away".
- "When merging into main, the two histories point at each other".
- "What follows", second paragraph (in the game-making practice, tasks merging into the thread).

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
`scenarios/todo/`:
- `work-record-on-branch.sh`: said and design go into the ledger; thoughts and changes go into the work record on the executor's branch (one file per requirement), invisible from other branches; `./loom show` shows both; a section's content is written via `./loom write`.
- `done-one-commit.sh`: when a requirement is done, its branch is squashed into one `[REQ-1]` commit on main, carrying `Loom-Id`, `Loom-Ledger` (reaching the design at the time), `Loom-Session` (both sessions present); the diff has the work record, and blame reaches it in one step; the branch is deleted, leaving only main; the ledger records the commit on main; forge a pointer outside the ledger, and `./loom check` calls it out.

Rewrites of approved ones (same names in `scenarios/todo/`, replacing the originals when implemented):
- `requirement-to-done.sh`: a section's content is written via `./loom write`, not by editing ledger files; after starting, work happens on the requirement's branch.
- `one-task-one-commit.sh`: approach and evidence are written via `./loom add` in the task's workspace; added: the task's commit carries `Loom-Id` and `Loom-Ledger`.
- `practice-swapped.sh`: the body is written via `./loom write`, not by editing ledger files.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
