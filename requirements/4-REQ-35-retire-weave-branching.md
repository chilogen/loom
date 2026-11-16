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
- 2026-11-17 好的，废弃需求30,然后你可以执行剩余三个需求的场景编写吗，这是合理的吗 (quantuzo)
- 2026-11-17 结合当前实际实现，评审一下啊REQ-33 34 35的设计，你看看还有什么不合理或者是不周到的地方吗 (quantuzo)
- 2026-11-17 这几个需求的设计和场景设计都很有问题，你重新做吧 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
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

### Proposed concrete interfaces for acceptance (awaiting human confirmation)

Use prototype-kit as the optional prototype module name. `./loom prototype <REQ>` creates/reuses prototypes/<REQ>-*/ in that requirement workspace without managing branches or adding a lifecycle status. `./loom add <REQ> tuning change=... said=...` preserves tuning and the human observation; the prototype reference rule remains an independently delivered rule.

Use playtest-kit for optional builds, feedback and triage. A ready build pins a full valid commit already on main and cannot later change that commit; a changed artifact/source is a new build. A build play entry `commit=<sha> text=<observation> by=<human>` identifies the version actually experienced and refuses mismatches. A new build inherits no previous play judgment; changing triaged feedback invalidates that judgment. These are proposed interfaces making the version-binding requirement executable, not an approval inferred from this scenario-writing request.

Preserve report with a `new requirement` suggestion replacing `new thread`; human-authorized feedback derivation produces a core defect with violates/repro or a new requirement, with back-links to the build feedback entry. Keep resources/performance optional. The deterministic metric and local storage fixtures verify enforcement without claiming real performance measurements or external publishing.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not approved. Review package: scenarios/todo/REQ-35-review.md on branch REQ-35-retire-weave-branching, workspace ../loom_worktree/REQ-35.

- scenarios/todo/modules-leave-git-to-engine.py: supplementary source scan against duplicate branch/worktree management.
- scenarios/todo/old-game-practice-gone.py: old modules/commands disappear; optional playtest supplies builds without mandatory per-requirement stages.
- scenarios/todo/prototype-is-optional-and-isolated.py: requirement-local prototype workspace and tuning history; no mandatory prototype phase or premature main inclusion.
- scenarios/todo/prototype-reference-guidance-survives.py: independently delivered production/prototype reference boundary rule.
- scenarios/todo/assets-without-old-practice.py: art-direction and art approval, file existence, license and generation evidence with requirement origins.
- scenarios/todo/performance-checks-the-selected-build.py: excess/missing metrics refuse build ready, acceptable metrics permit it, ordinary requirements need no build.
- scenarios/todo/build-and-playtest-bind-source-version.py: invalid or unlanded commits rejected, ready source immutable, played version matches, judgments do not transfer to new artifacts, changed feedback needs triage again.
- scenarios/todo/release-assets-prepares-requirement-workspace.py: local-backend push/pull and actual workspace-ready asset hydration without branching/weave or external services.
- scenarios/todo/playtest-feedback-leads-to-shared-work.py: versioned reports, human destination authorization and derivation into FIX/REQ rather than TASK/THREAD.

Concrete interface choices awaiting human review are specified in Design and REQ-35-review.md: prototype-kit plus prototype/tuning interface; playtest-kit with immutable ready-build commit and explicit play commit; report suggestions and human-authorized shared-work destinations. They are proposals, not pre-approved decisions.

scenarios/todo/REQ-35-retire-old-scenarios.patch proposes deleting only one-task-one-commit and order-then-start, and removing their temporary legacy runner fixture. Its context is the proposed REQ-34 runner; applicability was checked against that exact runner. Active approved scenarios/runner remain unchanged. Keep run-is-retired; the older driver scenarios were already retired by REQ-5.

All nine proposals were run exclusively through scenarios/run against current source: all fail as expected on missing optional module/new requirement capability, old dependencies/modules or duplicate Git-management code. The new downstream paths require REQ-33/34/35 implementation and cannot yet be fully runtime-validated. See scenarios/todo/REQ-35-validation.txt. Python syntax was checked; no actual Unity compile, benchmark, external upload or human playtest is claimed. Human design confirmation and scenario approval remain pending.

