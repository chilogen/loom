---
id: FIX-14
title: A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached
---
# FIX-14 A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-14 -->

## Changes <!-- @changes -->
- A finished deliverable's workspace is removed with it when nothing there would be lost (no uncommitted or untracked files): on dropped before the branch is archived, on done/fixed after landing and registration. A jitr profile registered at <workspace>/.jitr is unregistered first; if that fails the workspace is kept. A dirty workspace is kept with the reason. show/read_work find a landed deliverable's work record in its landing commit (merged: main@sha), since its workspace and branch are gone. Branch commit e309615.

## Results <!-- @results -->
- 2026-11-17 Rebased on main 8c83525 (FIX-12, FIX-15, FIX-13). Through scenarios/run: the three guards pass; dropped-branch-archived, done-merges-own-branch, done-one-commit, order-workspace, enter-workspace-recovery, completion-is-serial, work-record-on-branch, order-complete, page-work-record and workspace-rules-delivered (FIX-15) pass. A scratch check, not committed, confirmed that after dropped and after done a workspace's registered jitr profile (FIX-15's) is unregistered and jitr profile list stays ok (JITR_HOME isolated). Two approved scenarios fail: defect-fixed-lands-one-commit and requirement-to-done keep their cwd inside the workspace after fixed/done, which the approved guards require to be removed. With one added line each (os.chdir(fw) right after the completing ./loom set), both pass.
- 2026-11-17 Landing at 06:0x refused by acceptance: 78 of 79 scenarios pass; scenarios/defect-fixed-guarded.py fails because it keeps its cwd inside the FIX-1 workspace after status=fixed (FileNotFoundError: ./loom), the same cause as L-1. Nothing landed; main stays 8c83525. Log: FIX-14-landing.log in the session scratchpad.
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
- [x] L-1 Needs a human: the approved guards require the workspace to be gone after done/fixed, but two approved scenarios keep working inside it afterwards (scenarios/defect-fixed-lands-one-commit.py after 'status=fixed', scenarios/requirement-to-done.py after 'status=done') and fail on a deleted cwd. Proposed: add one line to each, 'os.chdir(fw)' right after the completing ./loom set; nothing asserted changes. Landing waits on that approval. → Approved by quantuzo 2026-11-17 (relayed to this session by the coordinator): add os.chdir(fw) after the completing ./loom set in both scenarios; done in the branch.
- [x] L-2 Needs a human: a third approved scenario, scenarios/defect-fixed-guarded.py, runs ./loom show from the removed workspace after fixed. Proposed (verified passing on a scratch copy): line 6 'framework()' becomes 'fw = framework().resolve()', and 'os.chdir(fw)' is added right after 'fix("caused_by=REQ-1")'; nothing asserted changes. Landing waits on that approval. → Approved by quantuzo 2026-11-17 (relayed to this session by the coordinator): "FIX14我同意，你继续执行吧". The two-line change is made on the branch.
