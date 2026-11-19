---
id: REQ-44
title: Duplicate checking searches deliverable content, not only exact about tags
---
# REQ-44 Duplicate checking searches deliverable content, not only exact about tags: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-44 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Wrote the two approved-design scenario drafts in scenarios/todo/: about-searches-ledger.py and new-shares-duplicate-search.py; no product implementation started.
- Replaced exact about-tag lookup with deterministic weighted full-text search over canonical ledger fields; added multi-word CLI parsing, explainable ranking, CJK bigrams, shared creation-time duplicate suggestions, and updated entry guidance. Implemented scenarios moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-20 Both draft scenarios were run only through scenarios/run and failed at the intended current boundary: ./loom about rejects the second and later search words as unrecognized arguments. No product code was changed.
- 2026-11-20 about-searches-ledger, new-shares-duplicate-search, and the existing find-by-concept scenario all pass through scenarios/run; ./loom check reports 68 deliverables, 0 errors and 0 warnings. The snapshot test setup was mechanically corrected to make its intentionally edited read-only file writable, without changing the approved behavior.
- 2026-11-20 The first full-suite completion attempt exposed one stale generated Claude Skill: every failing landing scenario reported only .claude/skills/loom/SKILL.md as an uncommitted generated change. Regenerated it with the workspace engine; the two REQ-44 scenarios, find-by-concept, after-status-only-through-gate, and upgrade-after-landing then pass together.
- 2026-11-20 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
