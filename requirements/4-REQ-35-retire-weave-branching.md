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
updated: 2026-11-16
depends_on: [REQ-34, REQ-5]
---

# REQ-35 Retire weave and branching; prototype and playtest become optional capabilities

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
提出：quantuzo，2026-11-16（REQ-30 拆出的第三步）

现状：`branching` 自己实现了一套开始、合入、丢弃和工作区，与引擎已有的重复；`weave` 把线程、任务、六角色、三循环和原型、构建、试玩捆在一起，素材、性能、试玩几个模块都依赖它。

想要：删除 `branching` 和 `weave`。它们里面属于游戏生产的能力保留下来，各自成为可以单独启用的模块：原型、构建与试玩（含反馈分诊）、素材、性能、大文件存储，都挂在需求和 main 上的提交上，不再依赖旧的协作实践。任何模块都不再自己做分支、工作区或合入。启用其中一个能力不给每个需求增加步骤。

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
依据 REQ-30 已确认的设计，本需求落其中四节：「线程就是需求，任务层级取消」「任何模块都不碰分支、工作区、合入」「管线只在四个已有接点挂上协作」「删重复，不删能力」。各项去向以「删重复，不删能力」的清单为准。

### 先后

依赖 REQ-34：场景已经不站在旧实践上。依赖 REQ-5：`branching` 的工作区和准备步骤要有引擎里的去处，才能删。

### 这一步的边界

不做 Unity 模块。不做下掉功能的机制（REQ-32）。构建和试玩记录标明源码版本、人的观察标明玩的是哪个版本，按「管线只在四个已有接点挂上协作」落在试玩能力里；出处的一般机制归 REQ-12。

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
提案，尚未批准。新场景在分支 `REQ-35-retire-weave-branching` 上：

- scenarios/todo/modules-leave-git-to-engine.py: 任何模块 tools/ 下的代码都不建、不切、不合、不变基分支，也不碰工作区
- scenarios/todo/old-game-practice-gone.py: weave 和 branching 不存在，它们的命令不认识；在游戏仓库启用试玩能力后多出构建，但需求不多出步骤

需要退役的已批准场景（它们守的行为随旧实践一起删除；退役需人授权）：

- one-task-one-commit（任务合入线程；一件事一个提交已由 done-one-commit 守着）
- order-then-start（branching 的 start 建分支和工作区）
- run-survives-rejection、run-until-human（驱动派单；REQ-5 的设计也要移除 loom run，先落地的那个负责退役）

尚缺、批准前要补的场景：原型能力、素材与性能模块改挂后的行为、构建与试玩记录绑定版本。

