---
id: REQ-33
title: A shared dev module declares the requirement, and the framework repository uses it
status: wanted
priority:
about: [practice, module, requirement]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
---

# REQ-33 A shared dev module declares the requirement, and the framework repository uses it

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the first step split out of REQ-30).

Current state: the requirement work item is declared in the framework repository's own project extension, `loom-dev`, and is unavailable to other projects. Game projects have a separate set of threads and tasks.

Wanted: an upstream module, `dev`, declares requirements and can be enabled by any project. The framework repository switches to it, keeping only framework-specific development concerns in its own extension. A project enabling only `dev` can take work from wanted to done using the same commands. Dropping a requirement records who decided. This step leaves the game side unchanged: `weave`, `branching` and the defaults for new game projects stay as they are.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on the confirmed design of REQ-30, this requirement implements only three sections: "One shared development module, used by Loom itself", "Two shared default gates; record who decided to drop work", and "No module manages branches, workspaces or merging" (`dev` itself observes this rule).

### Scope of this step

`dev` takes the requirement kind and its statuses, claims, merge declarations, entries, two gates, default developer role and templates, and the extensions that give defects branching and landing behavior. `loom-dev` retains scenario file conventions, `scenarios/run` acceptance, the guarding-scenario gate for defects, engine source rules and release hooks. Keep the section and field names `scenarios` and `scenarios_by`.

Why keep the names: more than a dozen approved scenarios already use them. More generic names would change only the wording while requiring another acceptance rewrite.

### What stays unchanged after implementation

The game practice and its scenarios stay unchanged. Except for the two listed below, existing scenarios pass without changes.

Why: establish the shared module in the framework repository itself before changing the game side, so any problems can only come from this step.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not yet approved. New scenarios are on branch `REQ-33-dev-module`:

- scenarios/todo/dev-shared-by-any-project.py: upstream module dev declares requirements; the framework repository's extension no longer declares any kinds; a project enabling only dev and the framework repository complete work using the same commands
- scenarios/todo/dropped-requirement-says-who.py: dropping a requirement records which human decided; an Agent cannot fill in the name on its own

Approved scenarios requiring changes (human authorization required):

- scenarios/dropped-branch-archived.py: supply decided_by when dropping; the guarded behavior stays unchanged
- scenarios/todo/supersede-when-newer-done.py (REQ-32; under scenarios/ if already implemented by then): the same change

