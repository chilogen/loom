---
id: FIX-30
title: loom show fails on older deliverables missing a legal template section without hinting that loom write adds it
---
# FIX-30 loom show fails on older deliverables missing a legal template section without hinting that loom write adds it: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-30 -->

## Results <!-- @results -->
- 2026-12-13 Pre-fix: scenarios/run scenarios/todo/show-hints-write-for-missing-template-section.py FAIL as expected (AssertionError: expected './loom write REQ-2 trace' in 'loom: REQ-2 has no part \'trace\'; nothing printed. Available sections: ...').
- 2026-12-13 Post-fix: scenarios/run show-hints-write-for-missing-template-section trace-section-arrives-on-upgrade PASS (2 scenarios in 2.4s).
- 2026-12-13 Acceptance passed (`scenarios/run`, run by the program on landing)

## Changes <!-- @changes -->
- loomkit/commands/show.py: hint ./loom write <ID> <anchor> when named_parts refuses a missing legal ledger template section; moved show-hints-write-for-missing-template-section.py to scenarios/.
