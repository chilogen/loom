---
id: REQ-38
title: Retire the # Approved: header in scenario files
status: wanted
priority:
about: []
owner:
design_by:
scenarios_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# REQ-38 Retire the # Approved: header in scenario files

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Every scenario file carries a `# Approved: <name>` header that a person or Agent copies in by hand once a human approves it. Nothing reads or checks it: REQ-34 left 26 of them blank on landing and nobody noticed, and 29 are blank on main now (plus one "awaiting human confirmation" and one `# Proposed:` variant). Who approved a scenario, and which version, is already in the ledger: the Scenarios / Guard section names the file, and scenarios_by / scenario_by with the basis digests record who approved which text.

Wanted: the header is gone — from every scenario file and from every rule, reconcile line and guide that asks for it — so approval is recorded in one place only. The repository keeps no duplicate and no compatibility path for it.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

