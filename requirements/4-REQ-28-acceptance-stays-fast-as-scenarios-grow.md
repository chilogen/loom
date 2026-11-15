---
id: REQ-28
title: Acceptance stays fast as scenarios grow
status: wanted
priority:
about: [scenario, acceptance]
owner: developer
design_by: quantuzo
scenarios_by:
from: []
created: 2026-11-14
updated: 2026-11-15
basis_design: 5707cb039e77f253
---

# REQ-28 Acceptance stays fast as scenarios grow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: `scenarios/run` runs the 48 scenarios one after another, so a full run takes several minutes. Each scenario rebuilds its whole world from scratch. Every scenario builds the example project, though only 12 use it, and 21 each copy, initialise and set up a fresh framework repository; one simple framework scenario takes about 2.4 s, of which `loom init` is 0.35 s. The same code is also verified twice: `done` runs the full suite, and cutting a version (`./loom upgrade`) runs it again on an identical tree. Every new requirement adds scenarios, so this keeps growing. Nothing records how long each scenario takes or which ones have ever caught a regression, so a later decision about which scenarios matter most would be a guess.

Wanted: a full acceptance run stays short as scenarios accumulate, without weakening "it reaches done only when all scenarios pass". The facts needed for any later decision about splitting scenarios into tiers are recorded from now on.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->
- [ ] Q-1 Verifying the same tree once: what counts as the same tree (the commit's tree hash, plus the verify command?), and where the passing result is kept so ./loom upgrade can trust it (the ledger, the work record, or a local file)?

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### Pay a scenario's setup once, not per scenario

`scenarios/run` builds each fixture (the fresh game repository, the example project, the framework copy) once per run. Each scenario then gets its own copy of a ready-made fixture, and only the fixtures it uses. A scenario still runs in an isolated directory and can't see another's changes. The fixed cost per scenario is what grows with the count, so cutting it pays more the more scenarios there are.

### Run scenarios in parallel

Scenarios are already isolated, so `scenarios/run` runs them concurrently, up to the machine's core count, and prints results in a stable order. A failure reads exactly as it does today.

### Verify the same tree once

Two runs of the full suite on an identical tree prove nothing more than one. When a run has passed in full on a tree, a later check that needs "all scenarios pass" on the same tree (`./loom upgrade` after `done`) uses that result instead of running again. Which results can be trusted, and where they are kept, is open question Q-1.

### Record the facts for a later tiering decision

Every run records, for each scenario, how long it took and whether it passed, in a local file outside the repository. This is evidence produced by the program, kept by nobody by hand. Nothing is split into tiers now: with no data, labeling scenarios "core" would be a guess. Together with each scenario's `# Checks:` line, which already says what principle it guards, these records are what a later tiering decision stands on, and that decision is the human's.

### Not in this requirement

- Tiers (core every time, slow ones in the background). That would change "done only when all scenarios pass", so it waits for the data above and a human decision.
- Picking which scenarios to run from the changed files. It's unreliable, and a full run once per landing is the safety net.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

