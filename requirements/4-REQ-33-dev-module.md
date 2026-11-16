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
updated: 2026-11-16
---

# REQ-33 A shared dev module declares the requirement, and the framework repository uses it

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
提出：quantuzo，2026-11-16（REQ-30 拆出的第一步）

现状：需求这种工作项声明在框架仓库自己的项目扩展 `loom-dev` 里，别的项目用不到；游戏项目另有一套线程和任务。

想要：需求由一个上游模块 `dev` 声明，任何项目都能启用。框架仓库改用它，自己的扩展只留下框架开发特有的东西。只启用 `dev` 的项目用同一组命令就能把一件事从想要走到完成。丢弃一个需求时记下是谁决定的。这一步不动游戏那边：`weave`、`branching` 和新游戏项目的默认都保持原样。

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
依据 REQ-30 已确认的设计，本需求只落其中三节：「一个共享开发模块，Loom 自己也用」「共享默认带两关，丢弃记是谁决定的」「任何模块都不碰分支、工作区、合入」（`dev` 自己遵守）。

### 这一步的边界

`dev` 拿走的是：需求这个种类及其状态、认领、合入声明、条目、两道关、默认的开发角色和模板，以及给缺陷加的分支与落地行为。`loom-dev` 留下的是：场景文件的约定、`scenarios/run` 验收、缺陷的守护场景关、引擎源码规则、发版钩子。节名和字段名保持 `scenarios`、`scenarios_by` 不变。

为什么不改名：这两个名字已经被十几个已批准的场景使用，改成更通用的词只换来措辞，却要再改一遍验收。

### 落地后什么不变

游戏实践和它的场景都不动。除下面列出的两个，现有场景原样通过。

为什么：先让共享模块在框架仓库自己身上站住，再动游戏那一半；出问题时只可能是这一步引入的。

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
提案，尚未批准。新场景在分支 `REQ-33-dev-module` 上：

- scenarios/todo/dev-shared-by-any-project.py: 需求由上游模块 dev 声明，框架仓库的扩展不再声明任何种类；只启用 dev 的项目和框架仓库用同一组命令把一件事走到完成
- scenarios/todo/dropped-requirement-says-who.py: 丢弃需求要记是哪个人决定的，Agent 不能自己填名字

需要改动的已批准场景（改动需人授权）：

- scenarios/dropped-branch-archived.py: 丢弃时补上 decided_by，守的行为不变
- scenarios/todo/supersede-when-newer-done.py（REQ-32，若届时已落地则在 scenarios/ 下）: 同上

