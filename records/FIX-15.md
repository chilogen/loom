---
id: FIX-15
title: An order's worktree gets none of the project's rules: jitr applies a profile by the session's directory, and the worktree that order and enter prepare has no jitr profile of its own
---
# FIX-15 An order's worktree gets none of the project's rules: jitr applies a profile by the session's directory, and the worktree that order and enter prepare has no jitr profile of its own: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-15 -->

## Changes <!-- @changes -->
- After enter prepares or reuses a workspace (order goes through it), it attaches the rules pack there with setup's own step (jitr_setup: register the workspace's jitr profile, add or refresh the pack), only when the main checkout has a jitr profile and the workspace isn't the main checkout. Guard moved to scenarios/workspace-rules-delivered.py.

## Results <!-- @results -->
- 2026-11-17 Rebased onto main c23e7ea. scenarios/run workspace-rules-delivered order-workspace enter-workspace-recovery framework-rules-delivered: 4 PASS. ~/.config/jit-rules/registry.yaml byte-identical before and after (scenarios/run isolates jitr via JITR_HOME). Unregistration on workspace removal is left to FIX-14, which has no removal code yet: whichever lands second wires jitr profile unregister into it.
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)
