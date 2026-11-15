---
id: REQ-11
title: Record the session locator when issuing an order
---
# REQ-11 Record the session locator when issuing an order: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-11 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-15 developer: Reuse the adapters and the ledger provenance mechanism for every posting. A metadata-only Codex adapter needs no generated configuration, and ambiguous automatic markers resolve to unknown. Orders snapshot the available source only at issuance; replay copies the original snapshot (or preserves its absence for historical orders) and issuance time. Existing role, claim and token rules are unchanged.
- 2026-11-15 developer: Full acceptance exposed an ambient-fixture assumption: scenarios/run inherited the real CODEX_THREAD_ID, so the existing checkpoint no-session scenario actually had a known session. Isolate caller provenance in disposable test fixtures, leaving production launchers and approved scenario bodies unchanged. The five REQ-11 scenarios continue to supply and verify their own explicit source environments.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Ledger writes detect Codex from CODEX_THREAD_ID independently of generated configuration; ambiguous automatic sources remain unknown. Orders store and return their initial issued_from separately from later postings. History displays source/session without folding different sources; checkpoint matches known harness/session pairs. Replay retains original posting and order provenance, including absent sessions and historical orders.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-15 Prepared five proposed Python scenarios in scenarios/todo with empty Approved headers and listed them in Scenarios. Ran only these five through scenarios/run before implementation: all five fail on the intended missing behaviors (Codex detection, order issued_from, history separating sessions, checkpoint source matching, and replayed order issuance metadata). This is a pre-implementation baseline, not acceptance success. Design approval remains current; scenarios await human approval.
- 2026-11-15 Both design and scenario gates are current (quantuzo). Filled the five approved scenario headers without changing their bodies; all five pass through scenarios/run, including legacy-order compatibility and cross-machine offline replay. Moved the implemented scenarios from scenarios/todo into scenarios/.
- 2026-11-15 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

