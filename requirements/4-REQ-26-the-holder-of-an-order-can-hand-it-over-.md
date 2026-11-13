---
id: REQ-26
title: The holder of an order can hand it over to the next one
status: wanted
priority:
about: [order, claim]
owner:
design_by:
scenarios_by:
from: [REQ-24]
created: 2026-11-13
updated: 2026-11-13
---

# REQ-26 The holder of an order can hand it over to the next one

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13 (while splitting REQ-24 between two Agents)

Current state: an order can only change hands by `--takeover`, which is refused until the claim has been quiet for `stale_after_hours`. When one Agent finishes its part of a requirement and another should continue on the same branch (a relay, not an interruption), there is no way to hand over: you wait out the quiet period or set `LOOM_STALE_AFTER_HOURS=0`, which bypasses the guard instead of saying what happened.

Wanted: the holder of an order can hand it over deliberately, saying what's done and what's next; the old token lapses at once, the next Agent takes the order without waiting, and the timeline records it as a handover, not a takeover.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

