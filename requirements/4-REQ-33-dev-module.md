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

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

