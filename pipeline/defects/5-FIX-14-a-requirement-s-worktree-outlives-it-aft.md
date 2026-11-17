---
id: FIX-14
title: A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached
status: fixed
violates: REQ-27
at:
repro: With the REQ-5 engine (main e6037d1): ./loom new requirement x; ./loom enter REQ-n (creates ../<project>_worktree/REQ-n); LOOM_GATE_BY=<human> ./loom set REQ-n status=dropped → expected the branch moved to refs/loom/archive/ and gone from git branch (REQ-27 'A dropped requirement's branch is kept out of sight'), saw '! … is checked out in …: not archived' and the branch still listed. Likewise after ./loom set REQ-n status=done the worktree stays at ../<project>_worktree/REQ-n on a detached HEAD. Removing such a worktree must also unregister its jitr profile when one was registered there: observed 2026-11-17, a worktree deleted after ./loom setup left its path in ~/.config/jit-rules/registry.yaml, and from then on jitr profile list failed for every project ('加载 profile <deleted path>/.jitr: … no such file or directory') until the line was removed by hand.
owner: developer
caused_by: REQ-5
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: 54b071e145e0085f
merged: main@fc885eecb389
---

# FIX-14 A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-14), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
Proposed, awaiting human approval. On branch `FIX-14-a-requirement-s-worktree-outlives-it-aft`:

- scenarios/todo/dropped-workspace-archived.py: dropping a requirement with a clean worktree archives its exact committed tip and content, removes its branch from everyday view, and removes the worktree and its registration without requiring a manual detach.
- scenarios/todo/done-workspace-cleaned.py: completing a requirement from its own clean workspace lands its content on main, deletes the branch, and removes the workspace and its registration; the main checkout remains on main.
- scenarios/todo/fixed-workspace-cleaned.py: fixing a defect from inside its own clean workspace lands its content on main, deletes the branch, and removes the workspace and its registration; checks continue from the main checkout.

Verified each through scenarios/run against unfixed source. Dropped: FAIL because the archive ref is missing while the branch is checked out in the worktree. Done and fixed: FAIL because the detached worktree remains after the content successfully lands and the branch is deleted. These guards cover clean, committed workspaces only; they do not authorize deleting uncommitted files.

Implementation handoff: existing approved scenarios that inspect a workspace after done/fixed may need to return to the main checkout before inspecting results (for example scenarios/defect-fixed-lands-one-commit.py). Any changes to approved scenarios require human authorization; none were changed here. No production code was changed.

## Said <!-- @said -->
- 2026-11-16 worktree是哪个需求加上的，这是它的设计实现问题 算个bug吧？ (quantuzo)
- 2026-11-16 可以，这是合理的，登记吧 (quantuzo)
- 2026-11-17 你更新一下FIX14，然后这么看我们的需求5需要做什么改动吗 (quantuzo)
