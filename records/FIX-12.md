---
id: FIX-12
title: The design-doc rule still tells Agents to draft designs in the retired sessions/ directory
---
# FIX-12 The design-doc rule still tells Agents to draft designs in the retired sessions/ directory: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-12 -->

## Changes <!-- @changes -->
- loom-dev.design-doc rule: drafts no longer go through sessions/<date>-<short-name>/design.md; the design goes into the requirement's Design section, a long one into a file in design/ that the section points to, with status draft until a human confirms. .jitr/loom unit and pack version regenerated from the rule. Guard scenario moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
- 2026-11-17 scenarios/run scenarios/todo/design-guidance-current-location.py: PASS after the fix (it failed before, as the guard records).
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Thoughts <!-- @thoughts -->
- 2026-11-17 developer: Cause: REQ-1 retired sessions/ (plan step 5) but the loom-dev design-doc rule body kept the old draft location; FIX-11 removed only its sessions/ example. Guard section left as written so its approval basis stays valid.
