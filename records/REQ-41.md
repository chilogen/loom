---
id: REQ-41
title: Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here
---
# REQ-41 Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-41 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-19 developer: Verified in code: send() (core/tools/snag.py) runs gh issue create with no search and titles the issue [SNAG-x] (downstream-local, collides across projects); nothing reads the issue back — the snag stays sent until a human sets it (inbox line in core/module.toml); no intake exists — GitHub issue #1 ([SNAG-1] from project Mechroam) is open here with no ledger counterpart; loom.gate-human (core/rules) is the gate that blocks ./loom snag send without the human's go-ahead.
- 2026-11-19 developer: The two missing directions share one mechanism: the fix's commit must carry the snag ID, written by the landing (a trailer), not by convention. Today the handoff text asks the fixer to 'write SNAG-1 in the commit message' and nothing checks it. If the landing writes it, the downstream upgrade can grep the version range for it, and this repo can verify its own landed history — the same proof seen from both ends.
- 2026-11-19 developer: Dropped approaches: (1) putting a project identity in the issue title to avoid collisions — no stable project name exists in a game repo (only the directory name); dedupe has to be search, not naming. (2) Full auto-close of the snag at upgrade time — the engine cannot run the snag's own @accept (it is a project-side proof), so it would close on a fix that references but doesn't resolve; judgment belongs to humans, commands present the computed criteria (issue state, referencing commit, version range).

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Design drafted: design/snags.md (Essence, Principles, Decisions Q-1…Q-4 with options and recommendations, End state), Design section points to its sections. Not confirmed: the four open questions stay the human's to answer.
- Design revised to the human's answers (Q-1, Q-2 accepted; Q-3, Q-4 reworked to the human's direction and resolved, their remaining choices posted as Q-5…Q-7 with options and recommendations in design/snags.md; Design section pointer updated).
- Snag synchronization is now a concrete bidirectional protocol: bounded directed send dedupe with a stable prepared/dispatched outbox; setup bootstrap plus overlapping updated_at watermark intake; received/open/tracking and reported/sending/sent states; repeated landing trailers; per-issue release outcomes; duplicate-chain and locked-ancestry verification before downstream human Acceptance.
- The engine now exposes practice-neutral derived, land, released, and upgraded lifecycle hook points. Release and upgrade reconciliation are idempotently retryable, and repeated Loom-Fixes-Snag trailers are preserved rather than collapsed.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-20 Prepared five proposed standard-library Python scenarios in scenarios/todo with empty Approved headers. Ran only those five through scenarios/run before implementation: all five fail at the intended missing behavior—send creates without candidate search, an ambiguous create has no sending outbox, setup imports no received snag, a requirement from a received snag leaves it open instead of tracking, and upgrade records no duplicate/fixed evidence. This is the pre-implementation baseline, not acceptance success; scenarios_by remains empty.
- 2026-11-20 Expanded snag-release-publishes-the-fixed-outcome.py after the multi-issue mapping question: one landing derives from two received snags and must preserve two repeated Loom-Fixes-Snag trailers; a second landing fixes a third; one release must publish three per-issue outcomes containing the appropriate shared/different commits. Its pre-implementation run still fails at the intended first missing behavior, received snags remaining open instead of tracking.
- 2026-11-20 The five approved REQ-41 scenarios pass (5/5). Full acceptance passes: 128 scenarios in 269.2s. Locked ./loom check reports 0 errors with one expected generated-file warning because it runs the pre-landing locked engine; the workspace source engine check reports 0 errors and 0 warnings.
- 2026-11-20 System-crash recovery revalidated the saved implementation: all five approved REQ-41 scenarios pass; workspace-source check reports 0 errors and 0 warnings; the full suite passes 128/128 in 301.8s.
- 2026-11-20 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

