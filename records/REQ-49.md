---
id: REQ-49
title: dev: add @trace section and traced=yes entry condition before building so new designs check historical deliverables on touched files
---
# REQ-49 dev: add @trace section and traced=yes entry condition before building so new designs check historical deliverables on touched files: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-49 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-12-03 developer: Kind-level enums were only checked by ./loom check, never on ./loom set, so traced=true would have been stored; added the check to Pipeline.transition so any kind enum (traced, asset type/source…) refuses a bad value at set time. The hook reads the doc via loom.Pipeline and loom.has_content, like scenario_lifecycle.py.
- 2026-12-03 developer: Existing scenarios were updated mechanically (an ast script inserted write trace + set traced=yes right after each requirement's first Scenarios write, with the same runner and env); four needed hand edits (example REQ-2 in extends-adds-conditions and said-in-chat, requirement-to-done's section helper, reapprove-only-selected-gate's loop). The example ledger itself was left without Trace on purpose: trace-section-arrives-on-upgrade relies on it predating the section.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Requirement template: traced: field and a ## Trace <!-- @trace --> section above Design with guidance (files touched, ./loom trace, findings per active deliverable, then traced=yes).
- dev: enums traced=[yes]; requirement:building hook tools/check_trace.py refuses building until Trace has content and traced=yes, naming ./loom trace <paths>, ./loom write <ID> trace, ./loom set <ID> traced=yes. No human gate.
- loom-developer role and dev's /loom skill: trace touched files before designing; the opening no longer says nothing else needs reading.
- ./loom set refuses values outside a kind's declared enums (before: only ./loom check flagged them).
- ./loom write into a section the template has but an older deliverable lacks inserts it (heading + template comment) at its template place, then writes.
- ./loom check: a template section missing from an older deliverable is a warning pointing to ./loom write <ID> <anchor>, not an error.
- 36 existing scenarios that move a requirement wanted → building now write Trace and set traced=yes first (Q-2); generated AGENTS.md/.claude regenerated.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-03 scenarios/run in the workspace: 140 scenarios, all PASS (including dev-requirement-traced-before-building and trace-section-arrives-on-upgrade, now moved out of scenarios/todo/).
- 2026-12-03 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

