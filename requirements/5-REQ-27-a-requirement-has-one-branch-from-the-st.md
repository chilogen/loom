---
id: REQ-27
title: A requirement has one branch from the start, and entering it is a loom command
status: done
priority: high
about: [branch, workspace, order]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-14
updated: 2026-11-14
basis_design: 84a7f2d936cdc2aa
basis_scenarios: 628a2d66346dd6e5
merged: main@296c8cf2aa41
---

# REQ-27 A requirement has one branch from the start, and entering it is a loom command

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: Loom only touches branches at the end. When a requirement is done, the engine squashes the branch you are standing on into one commit on main. Creating that branch, switching to it and keeping it up to date with main are left to plain git, and nothing ties a branch to its requirement. During REQ-24 this went wrong twice. The approved scenarios were written while the requirement was still being refined, before any branch existed, so they were committed straight onto main, and REQ-24 left two commits there instead of one. The other gap is that `done` merges whatever branch is checked out, so running it from the wrong branch would merge the wrong work. Refining (design docs, scenario files) already produces files in the repository, so it needs a place as much as building does.

Wanted: a requirement has exactly one branch from the moment it exists. Whoever works on it, refining or building, works there. Entering it is one loom command that brings the branch up to date with main. Parallel work happens only between requirements, never inside one.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->
- [x] Q-1 What happens to the branch of a dropped requirement: deleted, or kept as an archive tag like the branching module does? → kept, out of everyday sight: the branch moves to refs/loom/archive/<branch> and is deleted (quantuzo)
- [x] Q-2 Command name: ./loom enter <ID>, or another verb? → ./loom enter <ID>; what to do after a conflict is said in its stop message, not in docs (quantuzo)
- [x] Q-3 The approved scenario done-one-commit (and requirement-to-done, work-record-on-branch) work on a hand-made branch feat/REQ-1-page and expect done to squash it. The confirmed design says done takes only the computed branch (REQ-1-readable-page) and that without it there is nothing to merge, so done-one-commit now fails. Options: (a) update those older scenarios to use ./loom enter REQ-1 (a human changes approved scenarios); (b) keep a fallback: when the own branch doesn't exist, merge the checked-out branch only if its name carries the deliverable's ID (feat/REQ-1-page), never another's; (c) other. → neither: taking the order enters the branch, so the developer is on it from the start and never needs to know about branches; the hand-made feat/REQ-1-page lines in the older scenarios are leftovers and go (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### One requirement, one branch, one workspace

A deliverable whose kind declares `merge` (a requirement in loom-dev) owns exactly one branch. The branch name is computed from its ID and slug (`REQ-27-…`, the ledger file name without the priority tier), so it is computed, not stored. Work on a requirement, from refining to building, happens on that branch and in a single workspace. Parallel work happens between requirements, never inside one: two places working on one requirement can't share context and only drift apart.

Why: refining already produces repository files (`design/*.md`, `scenarios/todo/`). Without a branch of its own they land on main, as REQ-24's scenarios did. Owning the branch from the start also answers "where" without touching "who". Claiming still only records the owner, and nothing here changes status (REQ-23).

### Entering is a loom command: `./loom enter <ID>`

- If the branch doesn't exist yet, create it from main and switch to it. Uncommitted changes come along, so files written before entering go to the right place.
- If it exists, switch to it and rebase it onto main. This needs a clean workspace.
- loom runs every git step; the Agent only edits files. When the rebase conflicts, `enter` stops, lists the conflicted files and says, in that one message, to resolve them and run it again. That message is the only place this is taught; no role or doc repeats it. Running the same `./loom enter <ID>` again continues: loom stages the resolved files and continues the rebase, stopping again at the next conflict, until the branch sits on main. `./loom enter <ID> --abort` returns to where it was before entering.
- If the branch is checked out in another worktree, refuse and say where. A requirement lives in one workspace.
- Entering on its own doesn't claim and doesn't change status.

Why loom drives the whole rebase: resolving a conflict is the only part that needs judgment. If loom started the rebase and left `git add` and `git rebase --continue` to the Agent, one operation would run half through loom and half through raw git, which is how REQ-24's branch went wrong. Re-running the same command to carry on is how the ledger already works.

Why rebase, not merge: within one workspace nobody else holds the branch's commits, so rewriting them is safe, and the branch reads as a straight line on top of main. Squashing happens only when merging into main (`design/two-histories.md`), so the branch's own commits stay until then. They are what showed which half of REQ-24 introduced what.

### `done` is run from the requirement's own branch

`done` is accepted only while the workspace is on the deliverable's own branch. Anywhere else it is refused, and the refusal says to run `./loom enter <ID>` first. If the deliverable has no branch (the work was done on main), there is nothing to merge, as today. When main moved on and the branch no longer lands cleanly, `done` refuses and says to run `./loom enter <ID>` first, not `git merge main`.

Why: the scenarios that `done` runs, and the work record it commits, come from the workspace it is run in. Run from another branch, it would verify and record the wrong code. A developer is on its own branch from taking the order, so the refusal only stops a mistake. Decided by quantuzo, 2026-11-14, replacing "done merges the own branch from wherever it's run".

### A dropped requirement's branch is kept out of sight

When a requirement is dropped, its branch moves to `refs/loom/archive/<branch>` and the branch is deleted. The work stays reachable (`git log refs/loom/archive/…`) and isn't garbage-collected, but `git branch` and `git tag` don't show it. It sits next to the ledger under `refs/loom/`, so the everyday refs stay main, version tags and branches in progress (`design/two-histories.md`). Decided by quantuzo, 2026-11-14.

### Taking an order enters the branch; the developer never hears about branches

`./loom order <ID>` enters the deliverable before claiming it. If entering is refused (a dirty workspace, the branch checked out elsewhere, a conflict), nothing is claimed, and the refusal says what to do. From then on the Agent doing the work is already on the right branch and only has to finish and set `done`. No role, `AGENTS.md` line or order output mentions branches or `enter`, because what the Agent needn't act on, it needn't be told.

`./loom enter` is for the two moments without an order: refining a requirement in conversation (the entry guide says to enter before writing its files), and carrying on after a conflict, which the stop message itself explains.

The older scenarios that switch to a hand-made `feat/REQ-1-page` after taking the order (`done-one-commit`, `requirement-to-done`, `work-record-on-branch`) lose those lines: taking the order already put them on the branch. Decided by quantuzo, 2026-11-14 (Q-3).

### Not in this requirement

- Handing an order to the next Agent in the same workspace: REQ-26.
- Several requirements running at once, each in its own worktree: REQ-5, which builds on this branch-per-requirement.
- The game practice's own branching module (thread/task branches): unchanged. Only kinds that declare `merge` are covered.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/enter-creates-branch.sh: entering creates the requirement's own branch from main and switches to it; files written before come along; entering alone doesn't claim or change status; taking the order from elsewhere lands the workspace on the branch; a branch checked out in another worktree can't be entered here
- scenarios/todo/enter-rebases-onto-main.sh: entering again rebases the branch onto main, keeping its own commits in a straight line; a dirty workspace is refused and nothing moves
- scenarios/todo/enter-conflict-loop.sh: on a conflict enter stops, names the files and says to run it again; the Agent only edits files and re-runs it until done; --abort returns to where it was
- scenarios/todo/done-merges-own-branch.sh: done is run from the requirement's own branch: from another branch it is refused with "./loom enter" and nothing lands; from its own branch it lands only that branch; when it no longer lands cleanly the refusal says "./loom enter", not a git command
- scenarios/todo/dropped-branch-archived.sh: a dropped requirement's branch leaves git branch and git tag, and its work is kept under refs/loom/archive/
- scenarios/done-one-commit.sh, scenarios/requirement-to-done.sh, scenarios/work-record-on-branch.sh (changed): the hand-made feat/REQ-1-page branch after taking the order is gone, since taking the order already lands on the requirement's branch

