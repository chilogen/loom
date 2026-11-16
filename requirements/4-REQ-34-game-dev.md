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
updated: 2026-11-16
depends_on: REQ-33
---

# REQ-34 A new game repository starts on dev and game-dev, and the scenarios stand on them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
提出：quantuzo，2026-11-16（REQ-30 拆出的第二步）

现状：新建项目不选实践时得到的是 `weave`，带线程、任务、六角色和原型目录。验收用的两个环境（新游戏仓库、示例项目）也都建立在 `weave` 和 `branching` 上，所以约一半已批准的场景是借线程和任务来验引擎行为的。

想要：新游戏仓库默认启用 `dev` 和一个薄的 `game-dev`：有游戏仓库的脚手架和用需求来讲的项目介绍，没有线程、任务、原型和试玩，照样能把一个需求走到完成；怎样验收由项目自己加。验收的两个环境改建在 `dev` 和 `game-dev` 上，借线程验引擎行为的场景改用需求来验，守的行为不变。这一步之后 `weave` 和 `branching` 仍然存在、可以启用，只是不再是默认，也没有场景站在它们上面。

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
依据 REQ-30 已确认的设计，本需求落其中两节：「项目流程是对工作项的增补，不是另一套工作项」（`game-dev` 部分）和「不做迁移」。

### `game-dev` 只带脚手架和介绍

它不声明种类、关或角色，依赖 `dev`。脚手架和示例项目从 `weave` 搬来并改写成用需求讲；示例数据直接改写，不保留旧 ID。

### 场景换地基，不换它守的行为

`scenarios/run` 建的新游戏仓库用新的默认，示例项目改用 `game-dev` 的示例。借线程、任务验引擎行为的场景，把词换成需求和它的状态与关；每个场景头上那句「守什么」不变，变了的要单独指出来请人判断。

为什么放在这一步而不是退役那一步：先让所有场景离开旧实践并全部通过，之后删除旧实践时就没有场景会因它而失败，那一步只剩删除和重组。

### 这一步的边界

不删除 `weave` 和 `branching`，不重组原型、试玩、素材和性能模块。只验旧实践自身行为的场景（任务合入线程、`start` 建工作区、驱动派单）这一步不动，留给 REQ-35。

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

