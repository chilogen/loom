---
id: REQ-32
title: A requirement can supersede another: the old one stays done, and defects are pointed at the new one
status: wanted
priority: high
about: [ledger, requirement, defect, judgment]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-16
---

# REQ-32 A requirement can supersede another: the old one stays done, and defects are pointed at the new one

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-16 (while discussing REQ-30's design)

Current state: a requirement can point at others in two ways. `from` says what it derives from; `depends_on` says what it waits for, and holds it back until that one is done. There is no way to say that a later requirement takes an earlier one's place. When a landed feature is later removed or replaced, the old requirement stays done with nothing showing that its judgment no longer stands, and a defect can still be opened against it.

Wanted: a third relation, written on the new requirement and pointing at the one it replaces. The old requirement stays done, because it was. Once the new one is done, looking at the old one shows what replaced it, and a new defect against the old one is refused and pointed at the new one. It means the whole requirement is replaced; changing part of an earlier requirement stays `from`.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 需求之间是要有关联的，包括衍生需求，替代需求，依赖需求，现在我看已经有depends_on字段了 (quantuzo)
- 2026-11-16 好的开一个小需求，优先级定位高，我们可以先做它 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

