---
id: REQ-35
title: Retire weave and branching; prototype and playtest become optional capabilities
status: done
priority:
about: [practice, module, branch, workflow]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: [REQ-34, REQ-5]
basis_scenarios: 4aabcb9c5aabbdf7
basis_design: 1be95f65578d4d85
merged: main@161a96f33e4f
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
- 2026-11-17 quantuzo confirmed the design (including point 7 One release and 'retiring removes, it doesn't fence off') and approved the scenarios; Q-1 (a), Q-2 resolved (relayed by the lead agent on 2026-11-17) (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Design 4 says a build's commit can't change once ready, and the invariant allows only four engine points (workspace ready, entering a status, gates, own deliverables). The landed engine refuses only status entries; nothing refuses a field change, and a refused status entry even saves the other fields. How should 'commit can't change' hold? (a) recommended: a kind declares fields that are fixed from a status on (e.g. fixed = { ready = ["commit"] }), checked by the engine on every set, as part of the deliverable's own declaration; build-pins-a-landed-commit.py is written this way (set commit=… refused). (b) put the commit into the triage gate's basis: a change is allowed but makes the triage stale. (c) only ./loom check flags it. The same constraint shapes playtest-judges-the-version-played.py: an observation naming another commit is refused when the build enters feedback, not when it is added, since there is no hook on adding an entry. → (a): the build kind declares its commit fixed from ready on; the engine checks it on every edit. Decided by quantuzo.
- [x] Q-2 Design 1 now says no scenario asserts a retired concept is gone or refused. Approved scenarios outside REQ-35's list still do: game-starts-on-dev.py (title 'no thread, task, prototype or playtest'; line 29 no prototypes/ directory; line 32 README has no thread|THREAD|TASK|BUILD|prototype|playtest; lines 36-37 new thread / new task refused), framework-own-engine.py:35 (new thread refused), example-checks-clean.py:33 (example README has no THREAD), and run-is-retired.py (REQ-5: there is no ./loom run, launch settings start nothing). Recommendation: REQ-35 deletes the weave-word lines from the first three (game-starts-on-dev keeps its positive checks: modules, scaffolding, README in terms of requirements, dev's kinds/gates/roles, landing; its title loses 'with no thread, task, prototype or playtest'); run-is-retired, which retires REQ-5's run and not weave, goes to its own requirement. Or: leave all four as they are. → Handle all four in REQ-35: remove the assertions that a retired thing is absent or refused from game-starts-on-dev.py, framework-own-engine.py, example-checks-clean.py and run-is-retired.py, keeping every positive check; rename run-is-retired.py to a name about what it checks, not what was retired. Decided by quantuzo.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Supersedes the earlier proposal in full, and no longer leans on REQ-30's design. Starts after REQ-34 has landed.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev. A game production capability is an optional module that attaches to that collaboration only at four engine points — a workspace becoming ready, conditions for entering a status, human gates, and its own deliverables — never as steps of its own workflow.** Why: attached there, a capability keeps working however collaboration changes, and enabling one adds nothing to a requirement that doesn't touch it.

1. **weave and branching are deleted, with no migration**: no project uses them (quantuzo, 2026-11-17). Threads, tasks, the six roles, three loops and decisions go; requirements and defects cover that work. Retiring removes, it doesn't fence off: nothing keeps compatibility with them, and no scenario asserts they are gone or refused, since such a check is itself a way of keeping them.
2. **branching's remaining duties find owners.** Git branches, workspaces and landing are the engine's already (REQ-5). The per-workspace preparation command becomes dev's `prepare` setting, run when a workspace becomes ready, as `verify` runs on done. Its check that every commit subject on main names a deliverable is retired, not moved: it can't tell a landing from a hand-written subject, and a real audit would need a baseline for history made before landing existed. What depends on main being landed already checks it where it matters: a version is cut only on a landed commit, a build only on a commit on main; and the host's branch protection is what actually keeps hands off main.
3. **Prototypes become an optional module.** A prototype lives in its requirement's workspace, so it reaches main only by landing; tuning records and the rule that production code doesn't reference prototypes come along. Why: a prototype answers an uncertain direction before the design is confirmed; it isn't a status.
4. **Builds, feedback, triage and report join playtest-kit**, one playtest capability. A build's commit must be on main when it becomes ready and can't change after that, so a judgment about it can't drift to other source; an observation names the commit actually played; a judgment never carries over to another build or to changed feedback. Feedback becomes a defect or a requirement, and a human decides which. A release still needs a triaged build with no critical feedback, as playtest-kit's condition on release (7). Why: what was played is the evidence; a judgment about one version says nothing about another.
5. **asset-pipeline, perf-budget and release-assets stay**, requiring only what they use (core, and dev where they cite requirements), attached at the four points.
6. **No scenario stands on the old practice any more** (REQ-34 retired the last ones), so deleting it retires no acceptance.
7. **One release.** The engine's `./loom release <version> [<commit>]` tags a commit on main (main's tip by default) only after every module's `release` hook accepts it; modules add conditions, never a release command of their own. loom-dev's condition stays "landed, its scenarios passed when it landed"; playtest-kit's is "the commit is a triaged build's, with no critical feedback". In the framework repository `./loom upgrade` cuts its version through this same path. Why: one release concept; what a version must satisfy grows only by modules adding conditions.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written for approval. The first eight are new and each runs in a new game repository (core, dev, game-dev) with the named capability enabled; the last four revise approved scenarios (Design 1: no scenario asserts a retired thing is absent or refused); every positive check stays.

- capabilities-add-no-steps.py: with prototype, playtest-kit, asset-pipeline, perf-budget and release-assets all enabled, requirements and defects keep dev's statuses and gates, and a requirement touching none of them lands with dev's steps alone as one commit.
- prepare-runs-in-a-new-workspace.py: dev's `prepare` runs inside the workspace an order prepares; when it fails the order is refused with its output and nobody is claimed; fixed, the same order goes through.
- prototype-stays-in-its-requirement.py: a prototype under prototypes/ and its tuning record (change and the human's words, in the work record) stay off main until the requirement lands and are on main after; production code referencing prototypes/ fails ./loom check, naming the file.
- build-pins-a-landed-commit.py: a build with no commit, or a requirement's unlanded commit, can't become ready; on a commit on main it can, and from then on `./loom set <BUILD> commit=…` is refused.
- release-only-a-cleared-build.py: the engine's `./loom release <version> <commit>`, with playtest-kit's condition, refuses the commit of an untriaged build and of a triaged one with critical feedback, naming the build and tagging nothing; the commit of a triaged build without critical feedback is tagged even after main moves on.
- playtest-judges-the-version-played.py: a build whose observation names another commit can't enter feedback, naming that commit; one build's triage doesn't carry over to a new build; feedback added after triage brings the triage card back and blocks `./loom release` of its commit until a human triages again.
- feedback-becomes-shared-work.py: deriving a defect or a requirement from a feedback item is refused without a human's decision and posts nothing; with one, the new defect and requirement name the build and each item's line points to them.
- assets-and-performance-on-dev.py: an asset for a requirement is produced only after the art direction is confirmed, needs its generation record and a license, and is approved only by a human; a build over the performance budget can't become ready, one within can; an asset pushed to a local store is pulled into a newly prepared workspace.
- game-starts-on-dev.py (revises the approved one): title "…; a requirement lands with no thread, task, prototype or playtest, refused while the project's own verify fails" → "…; a requirement lands, refused while the project's own verify fails"; removed: `assert not Path("prototypes").exists()`, `assert not re.search(r"thread|THREAD|TASK|BUILD|prototype|playtest", intro)`, `refused(loom, "new", "thread", "parry")`, `refused(loom, "new", "task", "parry")` and the now unused `import re`.
- framework-own-engine.py (revises the approved one): removed `assert not any(Path(p).exists() for p in (".loom", "requirements", "sessions", ".jitr/units"))` and `refused(loom, "new", "thread", "parry")`.
- example-checks-clean.py (revises the approved one): removed `absent(Path(EXAMPLE / "README.md").read_text(), "THREAD")`.
- develop-by-taking-orders.py (replaces run-is-retired.py): title "there is no ./loom run, and launch settings left in a project's config or environment start nothing; developing by taking orders directly still works through …; scenarios/run, the acceptance entry, is still there" → "developing by taking orders directly works through a refused landing, a fix, a second landing and done; what waits on a human is listed; scenarios/run is the acceptance entry and takes only Python scenarios"; removed `contains(refused(ex, "run"), "invalid choice")`, `absent(ex("-h"), "loom run")`, the [run] / [roles.developer] launch settings with LOOM_RUN and `assert not started.exists()`; the [module.dev] verify fixture, the order, refused landing, fix, done, human list and scenarios/run checks are kept unchanged.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

