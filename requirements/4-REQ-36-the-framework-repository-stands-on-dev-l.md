---
id: REQ-36
title: The framework repository stands on dev; loom-dev keeps only what is Loom's own
status: wanted
priority:
about: [practice, module, acceptance]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-34]
created: 2026-11-17
updated: 2026-11-17
depends_on: REQ-33
basis_scenarios: fa4064ca851e350b
basis_design: b2da269a94b763bc
---

# REQ-36 The framework repository stands on dev; loom-dev keeps only what is Loom's own

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Split out of REQ-34 on quantuzo's decision (REQ-34#Q-1).

Current state: this repository declares the requirement in its own project extension, loom-dev, which mixes what every software project needs with what only Loom needs.

Wanted: this repository uses the upstream dev released by REQ-33 for its requirements, with `scenarios/run` as its acceptance setting; loom-dev keeps only what is Loom's own. Day-to-day work here looks the same as today, and every protection it has today still holds.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-17 这是之前写了错误的设计的AGent对你的设计的评价，你看看，一定要小心不要完全听信它的，他经常容易看似合理的把事情做的不必要的复杂和防守，仅供参考 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Starts after REQ-33 has landed and `./loom upgrade` has released a version containing dev.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev; a kind of project adds configuration or a module that continues dev, never a second set of work items.**

1. **This repository enables dev with `verify = "scenarios/run"`; loom-dev declares no kind.** Why: two modules declaring the requirement is the duplication REQ-33 removes.
2. **loom-dev keeps only what dev can't say for every project**: Python scenarios run through `scenarios/run` and approved by humans, the defect's guarding-scenario gate, engine source rules, the release check. It continues dev's developer role and entry guide by name. Why: each protection this repository has today survives, and nothing Loom-specific leaks into dev.
3. **Existing requirements need no rewrite**: dev keeps loom-dev's anchors and field names (REQ-33), and dropped ones already carry `decided_by`.
4. **Approved scenarios keep their guarantees**; only the parts that assumed loom-dev declares the requirement or holds its settings move to dev.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Planned, not yet written: the files are written after the design is confirmed, then shown for approval with the exact before → after of every existing scenario that changes.

- scenarios/todo/framework-stands-on-dev.py: the framework repository enables core, dev and loom-dev; loom-dev declares no kind; a requirement lands only when `scenarios/run` passes; a defect still needs its guarding scenario approved; the developer role and entry guide carry both dev's text and loom-dev's.

Existing, guarantees unchanged:
- lib.py: `verify()` sets dev's setting instead of loom-dev's.
- Framework scenarios that drop a requirement (dropped-branch-archived, supersede-when-newer-done) supply a human's `decided_by`.
- Any framework scenario that names loom-dev as the requirement's module; the exact set is confirmed when the files are written.

