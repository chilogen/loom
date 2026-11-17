---
id: REQ-35
title: Retire weave and branching; prototype and playtest become optional capabilities
status: wanted
priority:
about: [practice, module, branch, workflow]
owner:
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: [REQ-34, REQ-5]
basis_scenarios: 9ea5fbebb7048053
basis_design: 883926741e71b9ee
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
- 2026-11-17 req33只添加dev那game是怎么做的。为什么还保留了weave的概念，2听你的 (quantuzo)
- 2026-11-17 可以的，改吧 (quantuzo)
- 2026-11-17 这是之前写了错误的设计的AGent对你的设计的评价，你看看，一定要小心不要完全听信它的，他经常容易看似合理的把事情做的不必要的复杂和防守，仅供参考 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Supersedes the earlier proposal in full, and no longer leans on REQ-30's design. Starts after REQ-34 has landed.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev. A game production capability is an optional module that attaches to that collaboration only at four engine points — a workspace becoming ready, conditions for entering a status, human gates, and its own deliverables — never as steps of its own workflow.** Why: attached there, a capability keeps working however collaboration changes, and enabling one adds nothing to a requirement that doesn't touch it.

1. **weave and branching are deleted, with no migration**: no project uses them (quantuzo, 2026-11-17). Threads, tasks, the six roles, three loops and decisions go; requirements and defects cover that work.
2. **branching's remaining duties find owners.** Git branches, workspaces and landing are the engine's already (REQ-5). The per-workspace preparation command becomes dev's `prepare` setting, run when a workspace becomes ready, as `verify` runs on done. Its check that every commit subject on main names a deliverable is retired, not moved: it can't tell a landing from a hand-written subject, and a real audit would need a baseline for history made before landing existed. What depends on main being landed already checks it where it matters: a version is cut only on a landed commit, a build only on a commit on main; and the host's branch protection is what actually keeps hands off main.
3. **Prototypes become an optional module.** A prototype lives in its requirement's workspace, so it reaches main only by landing; tuning records and the rule that production code doesn't reference prototypes come along. Why: a prototype answers an uncertain direction before the design is confirmed; it isn't a status.
4. **Builds, feedback, triage, report and build release tags join playtest-kit**, one playtest capability. A build's commit must be on main when it becomes ready and can't change after that, so a judgment about it can't drift to other source; an observation names the commit actually played; a judgment never carries over to another build or to changed feedback. Feedback becomes a defect or a requirement, and a human decides which. A release tag still needs a triaged build with no critical feedback. Why: what was played is the evidence; a judgment about one version says nothing about another.
5. **asset-pipeline, perf-budget and release-assets stay**, requiring only what they use (core, and dev where they cite requirements), attached at the four points.
6. **No scenario stands on the old practice any more** (REQ-34 retired the last ones), so deleting it retires no acceptance.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Planned, not yet written: the files are written after the design is confirmed, then shown for approval. Unless said otherwise each runs in a new game repository (core, dev, game-dev) with the named capability enabled.

- scenarios/todo/old-practice-gone.py: weave and branching can't be enabled or chosen at init, and no module runs git branch, worktree, rebase or merge itself.
- scenarios/todo/capabilities-add-no-steps.py: with every game capability enabled, a requirement that touches none of them lands exactly as without them.
- scenarios/todo/prepare-runs-in-a-new-workspace.py: dev's `prepare` runs when an order prepares a workspace; when it fails, nothing is claimed.
- scenarios/todo/prototype-stays-in-its-requirement.py: a prototype is made in its requirement's workspace, keeps its tuning record, is absent from main until the requirement lands, and production code referencing it is flagged.
- scenarios/todo/build-pins-a-landed-commit.py: a build refuses to become ready on a commit not on main, and its commit can't change once ready.
- scenarios/todo/release-only-a-cleared-build.py: a release tag is refused for an untriaged build and for one with critical feedback, and otherwise lands on the build's commit.
- scenarios/todo/playtest-judges-the-version-played.py: an observation naming another commit is refused; a new build and changed feedback both need judging again.
- scenarios/todo/feedback-becomes-shared-work.py: a human sends a feedback item to a new defect or requirement, which links back to it.
- scenarios/todo/assets-and-performance-without-old-practice.py: art approval, license and generation records, the performance budget refusing a build, and assets pulled into a newly prepared workspace (local backend) all work without weave.

