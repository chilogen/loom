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

Wanted: new game repositories enable `dev` and a thin `game-dev` by default, with game repository scaffolding and a project introduction expressed in terms of requirements. They can complete a requirement without threads, tasks, prototypes or playtesting; each project adds its own acceptance checks. Rebuild the two acceptance environments on `dev` and `game-dev`, and rewrite scenarios that use threads to test engine behavior to use requirements while preserving the behaviors they guard. After this step, `weave` and `branching` still exist and can be enabled, but are no longer the defaults or the foundation for scenarios.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on the confirmed design of REQ-30, this requirement implements two sections: "Project workflows extend work items rather than introduce another set" (the `game-dev` part) and "No migration".

### `game-dev` contains only scaffolding and an introduction

It declares no kinds, gates or roles and depends on `dev`. Move scaffolding and the example project from `weave` and rewrite them in terms of requirements. Rewrite example data directly without retaining old IDs.

### Change the foundation of scenarios, preserving the behavior they guard

The new game repository created by `scenarios/run` uses the new defaults; the example project uses the `game-dev` example. Scenarios using threads and tasks to test engine behavior switch to requirements and their statuses and gates. Each scenario's opening statement of what it guards stays unchanged; any change must be identified separately for human judgment.

Why do this now rather than during retirement: first move all scenarios off the old practice and get them passing. Removing the old practice then causes no scenario failures, leaving only deletion and reorganization for that step.

### Scope of this step

Do not delete `weave` or `branching`, or reorganize prototype, playtest, asset or performance modules. Scenarios that test only the old practice's own behavior (merging tasks into threads, `start` creating workspaces, driver dispatch) stay unchanged in this step and belong to REQ-35.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
提案，尚未批准。新场景在分支 `REQ-34-game-dev` 上：

- scenarios/todo/dev-same-in-framework-and-game.py: 新建的游戏仓库和框架仓库用同一组命令把一件事走到完成，两边启用同一个 dev、都过两关、都落一个提交；游戏仓库没有线程和任务
- scenarios/todo/game-starts-thin.py: 新游戏仓库只带 dev 和 game-dev，game-dev 不声明任何种类；有脚手架和用需求讲的介绍，没有原型、构建和试玩，需求照样走到完成
- scenarios/todo/game-acceptance-is-the-projects-own.py: 游戏仓库里怎样验收是项目自己的：项目扩展加的检查不过就不能完成，过了就能，不涉及 scenarios/run

需要改动的已批准场景（初步清单，按文件头和用到的词分的，尚未逐个细读；逐个的改法在批准前补全，改动需人授权）：

- 验收环境本身：scenarios/run、scenarios/lib.py
- 新项目默认是什么：init-with-practice、fresh-game、example-checks-clean、practice-swapped
- 借线程、任务或示例项目验引擎行为，换词不换行为：by-hand、said-in-chat、judgment-binds-version、judgment-self-sufficient、priority-by-human、find-by-concept、no-loose-ends、terminal-statuses-sink、claim-moves-when-declared、stale-order-rejected、order-complete、defect-any-practice、extends-adds-conditions、extends-only-adds、module-answers-by-code、checkpoint-reads-only、checkpoint-matches-source-session、posting-source-metadata、snapshot-edits-stopped、reminder-when-named、page-knows-engine-words-only、page-work-record、page-offline、page-data-is-cli-data

