---
id: REQ-13
title: Connect the framework repository's rules pack to jitr
status: dropped
priority:
about: [rule]
owner:
design_by:
scenarios_by:
from: [REQ-1]
created: 2026-11-12
updated: 2026-11-16
---

# REQ-13 Connect the framework repository's rules pack to jitr

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised from REQ-1's left-undone item L-1 (2026-11-12): after merging, attach the framework repository's rules pack to jitr — its jitr profile was still registered with the old `.jitr/units`; run `./loom setup` in the main checkout to connect `.jitr/loom`.

**Dropped 2026-11-16 (quantuzo), replaced by FIX-11.** Why: this was written as a step to run, but the step can't succeed — `jitr pack add` refuses the pack because four generated units' examples contradict their own triggers — so what remains is not something wanted with a design to decide, but the product not doing what REQ-1 already judged. It has a repro and an acceptable behavior, which is a defect; the work continues in FIX-11.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 好的，改成FIX，REQ13我同意drop，你帮我执行吧 (quantuzo)
- 2026-11-16 需求13的废弃原因你没有写，之后能找到原因吗 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

