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

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

