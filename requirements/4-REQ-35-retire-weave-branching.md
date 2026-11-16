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
Draft, awaiting human confirmation. Supersedes the earlier proposal in full, and no longer leans on REQ-30's design. Starts after REQ-34 has landed.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev. A game production capability is an optional module that attaches to that collaboration only at four engine points — a workspace becoming ready, conditions for entering a status, human gates, and its own deliverables — never as steps of its own workflow.** Why: attached there, a capability keeps working however collaboration changes, and enabling one adds nothing to a requirement that doesn't touch it.

1. **weave and branching are deleted, with no migration**: no project uses them (quantuzo, 2026-11-17). Threads, tasks, the six roles, three loops and decisions go; requirements and defects cover that work.
2. **branching's remaining duties find owners.** Git branches, workspaces and landing are the engine's already (REQ-5). The per-workspace preparation command becomes dev's `prepare` setting, run when a workspace becomes ready, as `verify` runs on done. The check that every commit on main came from landing moves to core.
3. **Prototypes become an optional module.** A prototype lives in its requirement's workspace, so it reaches main only by landing; tuning records and the rule that production code doesn't reference prototypes come along. Why: a prototype answers an uncertain direction before the design is confirmed; it isn't a status.
4. **Builds, feedback, triage, report and build release tags join playtest-kit**, one playtest capability. A build pins a commit already on main and never changes it; an observation names the commit actually played; a judgment never carries over to another build or to changed feedback. Feedback becomes a defect or a requirement, and a human decides which. Why: what was played is the evidence; a judgment about one version says nothing about another.
5. **asset-pipeline, perf-budget and release-assets stay**, requiring only what they use (core, and dev where they cite requirements), attached at the four points.
6. **Acceptance that existed only for the old practice goes with it**: the weave/branching fixtures REQ-34 left, and scenarios whose sole guarantee was branching's behavior.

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

