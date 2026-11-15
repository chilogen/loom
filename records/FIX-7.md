---
id: FIX-7
title: Reapproving one stale gate on the page also approves the other gate
---
# FIX-7 Reapproving one stale gate on the page also approves the other gate: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-7 -->

## Thoughts <!-- @thoughts -->
- 2026-11-15 developer: Preparation only, awaiting approval of Guard. Minimal proposed fix: field-only page options already name the one gate to approve, so card() should preview only their explicit fields and judge() should write only those fields, filling explicit empty values with the human name. Keep required gate-field completion for options explicitly requesting a status transition. This keeps the existing page payload and CLI unchanged; no CAS, synchronization or ledger changes belong to FIX-7.

## Results <!-- @results -->
- 2026-11-15 Draft scenarios/todo/reapprove-only-selected-gate.py fails on the unfixed implementation under scenarios/run (exit 1). Both directions were exercised: REQ-1 chose design and remaining cards were []; REQ-2 chose scenarios and remaining cards were []. Line 70 rejects the missing scenarios card after choosing only design. The draft also guards the untouched approver, building status, one-gate write preview and separate approval of the remaining gate. Only the draft guard ran; product implementation is unchanged and Guard approval is pending.
- 2026-11-15 scenarios/run reapprove-only-selected-gate by-hand judgment-binds-version passes all three scenarios after the minimal field-only approval fix. The approved guard body and assertions are unchanged from draft commit 92114f3; only its Approved header and active path changed. ./loom check reports no errors. Full acceptance follows through the fixed transition hook.
- 2026-11-15 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Changes <!-- @changes -->
- Field-only page approvals now preview and write only the explicitly selected fields, so renewing one stale requirement judgment leaves the other awaiting its own approval. Explicit status transitions retain required gate-field completion. Activated the approved guard without changing its assertions.
