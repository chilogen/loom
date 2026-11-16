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
updated: 2026-11-17
---

# REQ-33 A shared dev module declares the requirement, and the framework repository uses it

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the first step split out of REQ-30).

Current state: the requirement work item is declared in the framework repository's own project extension, `loom-dev`, and is unavailable to other projects. Game projects have a separate set of threads and tasks.

Wanted: an upstream module, `dev`, declares requirements and can be enabled by any project. The framework repository switches to it, keeping only framework-specific development concerns in its own extension. A project enabling only `dev` can take work from wanted to done using the same commands. Dropping a requirement records who decided. This step leaves the game side unchanged: `weave`, `branching` and the defaults for new game projects stay as they are.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on the confirmed design of REQ-30, this requirement implements only three sections: "One shared development module, used by Loom itself", "Two shared default gates; record who decided to drop work", and "No module manages branches, workspaces or merging" (`dev` itself observes this rule).

### Scope of this step

`dev` takes the requirement kind and its statuses, claims, merge declarations, entries, two gates, default developer role and templates, and the extensions that give defects branching and landing behavior. `loom-dev` retains scenario file conventions, `scenarios/run` acceptance, the guarding-scenario gate for defects, engine source rules and release hooks. Keep the section and field names `scenarios` and `scenarios_by`.

Why keep the names: more than a dozen approved scenarios already use them. More generic names would change only the wording while requiring another acceptance rewrite.

### What stays unchanged after implementation

The game practice and its scenarios stay unchanged. Except for the two listed below, existing scenarios pass without changes.

Why: establish the shared module in the framework repository itself before changing the game side, so any problems can only come from this step.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
提案，尚未批准。新场景在分支 `REQ-33-dev-module` 上：

- scenarios/todo/dev-shared-by-any-project.py: 需求由上游模块 dev 声明，框架仓库的扩展不再声明任何种类；只启用 dev 的项目和框架仓库用同一组命令把一件事走到完成
- scenarios/todo/dropped-requirement-says-who.py: 丢弃需求要记是哪个人决定的，Agent 不能自己填名字

需要改动的已批准场景（改动需人授权）：

- scenarios/dropped-branch-archived.py: 丢弃时补上 decided_by，守的行为不变
- scenarios/todo/supersede-when-newer-done.py（REQ-32，若届时已落地则在 scenarios/ 下）: 同上

