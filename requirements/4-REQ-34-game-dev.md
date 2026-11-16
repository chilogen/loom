---
id: REQ-34
title: A new game repository starts on dev and game-dev, and the scenarios stand on them
status: wanted
priority:
about: [practice, module, scenario, acceptance]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: REQ-33
---

# REQ-34 A new game repository starts on dev and game-dev, and the scenarios stand on them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the second step split out of REQ-30).

Current state: creating a project without choosing a practice gives it `weave`, including threads, tasks, six roles and a prototype directory. Both acceptance environments (a new game repository and the example project) are also built on `weave` and `branching`, so roughly half the approved scenarios use threads and tasks to test engine behavior.

Wanted: new game repositories enable `dev` and a thin `game-dev` by default, with game repository scaffolding and a project introduction expressed in terms of requirements. They can complete a requirement without threads, tasks, prototypes or playtesting; each project adds its own acceptance checks. Rebuild the two acceptance environments on `dev` and `game-dev`, and rewrite scenarios that use threads to test engine behavior to use requirements while preserving the behaviors they guard. The framework repository itself switches from declaring the requirement in `loom-dev` to the upstream `dev` released by REQ-33, keeping only framework-specific development concerns in `loom-dev`. After this step, `weave` and `branching` still exist and can be enabled, but are no longer the defaults or the foundation for scenarios.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 我怎么确认一个项目应该用dev+loom_dev还是 dev+game_dev  loom_dev和game_dev相当于一个子profile吧 你帮我审查REQ-34中会修改的已有验收场景，前后会是怎样 (quantuzo)
- 2026-11-17 你还没有回答实际开发中，项目怎么决定自己是走dev+loom_dev还会四dev+game_dev，是不同的cli命令吗 (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)
- 2026-11-17 并进 REQ-34 (quantuzo)
- 2026-11-17 好的，废弃需求30,然后你可以执行剩余三个需求的场景编写吗，这是合理的吗 (quantuzo)
- 2026-11-17 结合当前实际实现，评审一下啊REQ-33 34 35的设计，你看看还有什么不合理或者是不周到的地方吗 (quantuzo)
- 2026-11-17 这几个需求的设计和场景设计都很有问题，你重新做吧 (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 Should switching this repository to dev (design point 1) be its own requirement? It doesn't depend on the game side, could land sooner, and keeps this requirement's scenario review smaller.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Supersedes the earlier proposal in full. Starts after REQ-33 has landed and `./loom upgrade` has released a version containing dev.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev; a kind of project adds configuration or a module that continues dev, never a second set of work items.** This step makes both existing kinds of project stand on it, and with them the acceptance.

1. **This repository switches to dev.** loom.toml enables dev with `verify = "scenarios/run"`; loom-dev declares no kind and keeps only what is Loom's own: Python scenarios run through `scenarios/run` and approved by humans, the defect's guarding-scenario gate, engine source rules, the release check. It continues dev's developer role and entry guide by name. Why: loom-dev then says only what dev can't, and every protection this repository has today survives.
2. **A new game repository is dev plus a thin `game-dev`.** `loom init` defaults to game-dev, whose scaffold enables dev with it; game-dev brings game scaffolding and the introduction, and declares no work item, gate or role. The game project's acceptance is its own `verify`. Why: making a game is the same collaboration; what is specifically game work is optional capabilities (REQ-35).
3. **A practice is chosen once, explicitly, at init.** `--practice` names what the project is; the modules it needs come from its scaffold, and a practice whose required modules can't be enabled is refused before anything is created. No detection from source files, no profile command.
4. **The example project is rewritten as requirements**, with content that a check on empty data can't pass. No old IDs (loom-dev.from-scratch).
5. **Acceptance stands on what projects actually use.** Every approved scenario keeps its guarantee and its negative cases; only the vocabulary moves. A scenario that used threads or tasks merely as some work item now uses requirements; one that proves the engine is practice-neutral keeps its own custom practice and stops leaning on weave; behavior that exists only in weave or branching keeps an explicit weave/branching fixture, which REQ-35 retires with them. Why: a rewrite that weakens an assertion silently loses acceptance a human approved.
6. **Optional game capabilities wait for REQ-35.** asset-pipeline, perf-budget, playtest-kit and release-assets still require weave, so a new game repository starts without them; no game project exists yet, so nothing is lost.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not approved. Concrete package: scenarios/todo/REQ-34-review.md on branch REQ-34-game-dev, workspace ../loom_worktree/REQ-34.

New proposal files:

- scenarios/todo/dev-same-in-framework-and-game.py
- scenarios/todo/game-starts-thin.py
- scenarios/todo/game-acceptance-is-the-projects-own.py
- scenarios/todo/init-selects-project-composition.py (default/explicit game-dev plus dev-only initialization; one command enables a valid dependency set)

scenarios/todo/req34/ contains concrete proposed copies of all 29 previously reviewed existing scenarios, a workspace-aware helper, proposed runner and exact new example data. scenarios/todo/REQ-34-existing-scenarios.patch packages those changes for human review and application after approval. The existing approved scripts and active runner are untouched. Proposed changed versions have blank approval headers.

The example is explicitly three items: REQ-1 wanted dash, REQ-2 wanted parry, REQ-3 human-dropped retired idea. Manifest, count and individual-ID checks prevent success on empty data. Tests establish their own approvals. The runner supplies explicit weave/branching fixtures only for one-task-one-commit and order-then-start until REQ-35 retirement.

The detailed 29-item before/after review remains in Design. The copies preserve custom newspaper/CHORE tests, advancing claims, uncommon terminal names, alpha/beta merge conflicts and specific refusals, independent judgment-card identity, source/session metadata on ledger entries, declared order scope, page neutrality and no-run direct-order review/resubmission. Added wrong-tier detection is marked as new coverage. No existing behavior is retired by this package.

All 33 scenario proposals were run exclusively through scenarios/run. Baseline: 10 generic/preserved cases pass; 23 fail on the old default modules, absent dev/game-dev and absent new example requirements/data. The new-practice paths require REQ-33/34 implementation and the proposed harness; current failures are not acceptance. Subsequent paths behind missing dependencies cannot yet be runtime-validated. See scenarios/todo/REQ-34-validation.txt. Python syntax and complete patch applicability were checked.

Human design confirmation and scenario approval remain pending, including the concrete old-scenario rewrites and explicitly added coverage. Full active-suite passing remains required for done.

