---
id: REQ-45
title: An occupied order identifies its holder and lets the initiating user authorize an early takeover
---
# REQ-45 An occupied order identifies its holder and lets the initiating user authorize an early takeover: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-45 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Implemented qualified active-order occupancy: immutable issuing source, initiated-by provenance, machine/workspace locator, token-authenticated activity source, and explicitly unsourced Git/workspace observations share the takeover idle basis.
- Added initiating-user-authorized early forced takeover with by-hand/by-proxy provenance, atomic token replacement, displaced-occupancy audit, token-free public views, replay preservation, and historical-order compatibility; moved the four approved scenarios into scenarios/.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-20 Prepared four proposed Python scenarios in scenarios/todo with empty Approved headers and listed them in Scenarios. Ran all four through scenarios/run before implementation: each fails on its intended missing behavior (initiating-user occupancy metadata, qualified branch activity, early takeover authorization, and replayed initiating-user provenance). This is a pre-implementation baseline, not acceptance success; scenario approval is still required.
- 2026-11-20 Subagent implementation passed the four approved scenarios (4/4), nine related regressions (9/9), full acceptance (113/113 in 203.7s), and git diff --check. Root review then independently passed the four approved scenarios plus six key order/source/replay regressions (10/10 in 16.5s) and found no token disclosure or refused-attempt side effects.
- 2026-11-20 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

