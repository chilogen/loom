---
id: REQ-35
title: Retire weave and branching; prototype and playtest become optional capabilities
status: wanted
priority:
about: [practice, module, branch, workflow]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: [REQ-34, REQ-5]
---

# REQ-35 Retire weave and branching; prototype and playtest become optional capabilities

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the third step split out of REQ-30).

Current state: `branching` implements its own start, merge, drop and workspace mechanisms, duplicating the engine. `weave` bundles threads, tasks, six roles and three loops with prototypes, builds and playtesting. The asset, performance and playtest modules depend on it.

Wanted: delete `branching` and `weave`. Retain their game production capabilities as modules that can be enabled independently: prototypes, builds and playtesting (including feedback triage), assets, performance and large-file storage. Attach them to requirements and commits on main, removing their dependence on the old collaboration practice. No module manages branches, workspaces or merging itself. Enabling a capability does not add steps to every requirement.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on the confirmed design of REQ-30, this requirement implements four sections: "Threads become requirements; remove the task hierarchy", "No module manages branches, workspaces or merging", "Pipelines connect to collaboration at only four existing points", and "Remove duplication; retain capabilities". The list in "Remove duplication; retain capabilities" determines where each capability goes.

### No compatibility for existing game projects

There are no game projects using weave or branching (quantuzo, 2026-11-17). Deleting them needs no migration, upgrade refusal or compatibility path.

### Prerequisites

Depends on REQ-34: scenarios no longer rest on the old practice. Depends on REQ-5: the workspace and preparation steps in `branching` need a home in the engine before they can be deleted.

### Scope of this step

Do not implement a Unity module or the mechanism for removing features (REQ-32). Build and playtest records identify the source version, and human observations identify the version played. Implement this in the playtest capability as specified in "Pipelines connect to collaboration at only four existing points". The general provenance mechanism belongs to REQ-12.

### Revision after REQ-34 acceptance review (proposal, 2026-11-17)

Project specialization is module composition, not a new profile engine: dev supplies shared collaboration; game-dev stays scaffolding/introduction only; optional prototype/playtest/assets/performance modules supply product capabilities. Keep engine source/scenario/release policy in the framework's local loom-dev. No module regains branch/workspace/merge management.

REQ-34 keeps legacy-only acceptance on explicit fixtures during the transition. This step removes those fixtures only together with approved retirement or replacement of the old behavior. Preserve custom-practice engine tests for advancing claims, uncommon terminal names and extension conflict rules; those capabilities do not disappear with weave.

REQ-5 has already removed loom run and retired run-survives-rejection/run-until-human. They are no longer work to retire here. Keep the replacement run-is-retired scenario and all its guarantees, including direct orders and review/resubmission behavior; do not treat it as obsolete driver dispatch.

Before scenario approval, specify observable acceptance for prototype isolation/use, asset/performance integration without the old practice, and exact source-version binding of builds and playtest judgments. A source regex scan alone is insufficient evidence that these capabilities still work. Existing proposal scripts also need adaptation to returned workspaces. No approved scripts or production code change in this refinement.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not yet approved. New scenarios are on branch `REQ-35-retire-weave-branching`:

- scenarios/todo/old-game-practice-gone.py: weave and branching no longer exist and their commands are unrecognized; enabling playtesting in a game repository adds builds without adding steps to requirements

Approved scenarios to retire (the behaviors they guard disappear with the old practice; retirement requires human authorization):

- one-task-one-commit (merging a task into a thread; done-one-commit already guards one commit per piece of work)
- order-then-start (branching's start creates a branch and workspace)
- run-survives-rejection and run-until-human were already retired by REQ-5; do not retire them again. Preserve their active replacement scenarios/run-is-retired.py (adaptation belongs to REQ-34).

Scenarios still missing and required before approval: the prototype capability, behavior after reconnecting the asset and performance modules, and version binding for build and playtest records.

Review prerequisites (2026-11-17): coordinate removal of temporary legacy fixtures with the two old-practice scenario retirements above; preserve generic custom-practice coverage; update proposal scripts to work in order.workspace. Prepare missing behavioral scenarios and concrete approved-scenario retirement/replacement diffs for human review before requesting approval.

