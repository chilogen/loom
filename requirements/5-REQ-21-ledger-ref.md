---
id: REQ-21
title: The ledger is nobody's branch: it lives at refs/loom/ledger, is written only by ./loom, and every commit can say what it did
status: done
priority: high
about: [ledger, claim]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-18]
created: 2026-11-12
updated: 2026-11-12
basis_design: 3512157cdd881e08
basis_scenarios: 3079f6462bf94bc5
merged: main@df2749f806f4
---

# REQ-21 The ledger is nobody's branch: it lives at refs/loom/ledger, is written only by ./loom, and every commit can say what it did

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12 (split out of REQ-18)

Current state: the ledger is the `ledger` branch, with a checked-out `.ledger/` worktree, and anyone can commit to it directly: "manual edit" commits with unclear authorship appear, and someone ran `filter-branch` on it. Ledger commit titles are free text, so questions across deliverables (who let what through last month, which claims were released) can only be answered by grepping titles.

What's wanted:
- The ledger is at `refs/loom/ledger`, invisible in the branch list, with no checked-out worktree, written only by `./loom`. Writes run the command on the ledger's latest state, and if rejected start over on the new latest state; when two machines claim the same thing at once, the later one fails. History is a straight line.
- Humans can still browse the ledger in the read-only snapshot `.ledger/`; edits aren't posted, and the next `./loom` overwrites them.
- Every ledger commit states with trailers which deliverable it wrote (`Loom-Id`), which kind of event (`Loom-Event`) and who judged; entry events record the entry's name (`Loom-Entry: said`). `./loom history` can filter across deliverables by event and by person.
- Ledger commit messages hold only English and identifiers (such as `REQ-21 add said (quantuzo)`), with no display names and no copied free text like titles and said words, and no Chinese from now on.
- One command can write several entries of the same kind, one commit per run; `./loom history` folds consecutive entry events of the same kind into one line stating the count; the history itself isn't merged.

Running ahead of the remote while offline and replaying by command on sync is in REQ-14.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 现在req18是不是太大了，需不需要拆分需求实现呢？还是你有信心能在一个需求中做完 (quantuzo)
- 2026-11-12 拆吧，听你的，另外各个需求的设计确认和场景批准我现在直接同意，你不要问我了 (quantuzo)
- 2026-11-12 现在我还能看到ledge分支，比如经常有好几个add 原话，后面实现完会变成add said英文吗；另外如果连续几个一样的，是不是可以合并commit，要不要加到需求和设计中 (quantuzo)
- 2026-11-12 加到REQ 0021中，另外我希望ledger记录都是英文，以后也不要出现中文 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md`:
- "The ledger is nobody's branch, written only by `./loom`": the first and second paragraphs and the snapshot paragraph; the paragraph on replay when local runs ahead of the remote belongs to REQ-14.
- "A ledger commit can say what it did" (including: commit messages use only English and identifiers; one command writes several entries; history folds consecutive entries of the same kind).

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
`scenarios/todo/`:
- `ledger-not-a-branch.sh`: the ledger is at `refs/loom/ledger`, not in the branch list, with no checked-out worktree; when two machines claim the same requirement at once, the later one re-runs on the latest ledger and the claim fails; the ledger history has no merge commits and no "manual edits".
- `ledger-snapshot.sh`: `.ledger/` is a read-only snapshot, not in git, stating which commit it was exported from; edits aren't posted, ./loom doesn't read it, and the next run overwrites them; when the ledger changes only changed files are rewritten; if deleted, re-export with `./loom ledger snapshot`.
- `ledger-trailers.sh`: every ledger commit carries `Loom-Id` and `Loom-Event`; gate judgments can be listed from trailers alone (which deliverable, who, with basis), and setting priority doesn't count as a gate; `./loom history --event` and `--by` can filter across deliverables; commit messages have no Chinese characters, the title is `add said`, with `Loom-Entry: said`; one command writing two said entries adds only one commit; three consecutive said entries are one line in history stating 3, while the ledger still has two commits.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
