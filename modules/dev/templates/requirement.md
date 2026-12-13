---
id: {{id}}
title: {{title}}
status: wanted
priority:
about: []
owner:
design_by:
scenarios_by:
traced:
decided_by:
from: {{from}}
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ (+ Trace written, traced: yes) → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Trace <!-- @trace -->
<!-- Before designing (and updated if Design introduces new breaking changes): (1) the existing files this requirement expects to modify or remove (or "greenfield" if none), what ./loom trace <paths> returned for them (follow pre-refactor paths when a traced deliverable moved or split them), and for each active deliverable found (./loom show <OLD-ID> design scenarios): compatible, conflicting, superseded, or an open question; (2) for any breaking change (deletion, rename, signature/visibility/contract change, or data/storage/config schema change), a repo-wide reference scan across production code, tests, and config/script/asset files recording the affected blast radius (or note that no breaking change is introduced). Then ./loom set <ID> traced=yes; building waits on both. -->

## Design <!-- @design -->
<!-- The principles, core architecture, contracts and their why, trade-offs, and user-facing/system entrypoints (or pointers to the sections of a longer design document) — not an exhaustive file-change list (which belongs in Trace). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project's resolved scenario contract accepts: one per line, each by its stable reference, with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
