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

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

