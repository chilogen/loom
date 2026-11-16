---
id: FIX-18
title: A refused order still prepares the deliverable's workspace: it rebases the branch, attaches jitr and runs workspace:ready before finding the order is taken
status: fixed
violates: REQ-5
at:
repro: With v0.0.11 (8c83525): take ./loom order REQ-n --as developer, move main, then from another session run ./loom order REQ-n --as developer again (refused: 'already been taken', or --takeover under the 2h limit). Seen: before refusing, cmd_order ran enter(), which caught the branch up to main inside REQ-n's worktree, attached jitr and ran workspace:ready hooks — in the worktree another session is working in. Expected per REQ-5 (several orders at once): an order that is refused changes nothing — neither the claim nor the workspace. Cause: loomkit/commands/order.py prepares the workspace before issue() checks whether the order can be taken; the take-ability check is read-only and can run first. Reproduced 2026-11-17 by script in scratchpad/fix17.
owner: developer
caused_by: REQ-5
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: d9d8813c329c1699
merged: main@781843d06cd1
---

# FIX-18 A refused order still prepares the deliverable's workspace: it rebases the branch, attaches jitr and runs workspace:ready before finding the order is taken

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-18), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
`./loom order` prepares the deliverable's workspace (enter: catch the branch up to main, attach jitr, run workspace:ready) before checking whether the order can be taken. So an order refused as already taken, or a --takeover under the stale limit, still rebases the branch in the worktree another session is working in and re-runs its preparation. REQ-5 judged that a refused order changes nothing — neither the claim nor the workspace.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/refused-order-leaves-workspace.py: with REQ-1 taken and its branch carrying a commit, and main moved on, ordering REQ-1 again is refused ("already taken"), and so is --takeover under the limit; afterwards REQ-1's worktree HEAD and branch are unchanged (not rebased onto main), its workspace:ready hook did not run again, the main checkout's HEAD, branch and status are unchanged, and the original order's token still posts (nothing claimed or taken over).

Verified through scenarios/run against unfixed source (8c83525): FAIL at the worktree HEAD check — the refused order had already rebased the branch onto main.

## Said <!-- @said -->
- 2026-11-17 This is simple; approve the design and the guarding scenario on my behalf. (Given to the coordinator on 2026-11-17 and relayed to the developer; the guard approval below is by proxy on that instruction.) (quantuzo)
- 2026-11-17 那还是修复吧，这个很简单你就帮我批准设计和场景好了，然后开subagent落地做到完 (quantuzo)
