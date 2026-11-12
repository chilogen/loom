---
id: REQ-18
title: Clean up branch management: the ledger records only shared facts, one commit per requirement on main, changing the lock needs no commit
status: wanted
priority: high
about: [ledger, session, claim, provenance]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-18 The ledger records only shared facts, the work process travels with the code, one commit per requirement on main

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12

Current state:
- The commits on the `ledger` branch are messy. Everyone commits to it directly, and one piece of work's half-written thoughts and changes are interleaved with other people's claims and judgments; there are also "manual edit" commits with unclear authorship, and someone even ran `filter-branch` on it (leaving `refs/original`). It looks like a branch, so humans and Agents treat it like one: checking it out, editing it by hand, rewriting it.
- Commits on main are messy too: Agents commit many times on feature branches, and humans want to fixup/squash, but rewriting shared history doesn't work when several people collaborate.
- Tracing back from code got weaker. When `sessions/` was still on main, a commit's diff had both the code and the plan and changes of the time; now blame lands on a commit with only `[REQ-xxxx]` in the message, and jumping to the ledger shows only how the requirement looks now, not how it looked then. Session IDs are only recorded on ledger commits, and REQ-2's ledger commits recorded none (`Loom-Harness: unknown`).

What's wanted:
- The ledger records only facts others need to see right away: status, claims and orders, priority, human input (wanted, said), gates and their basis (design, scenarios). A requirement has only a handful of status changes on the ledger, reading as a clean event stream.
- How it was made (thoughts, changes, results, left undone) travels with the feature branch and merges into main together with the code.
- The ledger is no longer a branch: it lives at `refs/loom/ledger`, invisible in `git branch`, with no checked-out worktree, written only by `./loom`; when a push is rejected, the command re-runs on the latest state, so history is always a straight line. Tested on GitHub: custom refs can be pushed and pulled, non-fast-forward pushes are rejected, `--force` pushes go through.
- When a requirement is done, `./loom` squashes the feature branch into one commit `[REQ-xxxx] <title>` on main, carrying `Loom-Req`, `Loom-Ledger` (the ledger's commit at the moment it was done) and `Loom-Session` (every session the requirement went through, gathered from the ledger). Commit as often as you like on the branch; nobody's history gets rewritten. Blame a line of code, and you get the requirement text of the time, the work record of the time, and every session.

Related: REQ-14 (push the ledger to the remote), REQ-11 (session locator), REQ-17 (remove checkpoint).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 现在我觉得最乱的是有些AI经常容易创建出很多个commit让我觉得很乱，我都想给他们commit fixup squash 到一个commit，但是这个在多人协作的场景下就不合理了，而且当前是不是没有了git blame找到当时的session做回溯的能力 (quantuzo)
- 2026-11-12 但是账本分支上的提交还是很乱，谁都直接往上提交而且没有特性分支的概念 (quantuzo)
- 2026-11-12 也就是说你又恢复了session，你的看法是session和ledger都不可少，但是我觉得这样的话ledger的作用就降了不少，他只是一个公共的状态池了对吧，如果是这样还需要用代码分支来维护吗 (quantuzo)
- 2026-11-12 好的，起草一个需求，优先级为高 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
