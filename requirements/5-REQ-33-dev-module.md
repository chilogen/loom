---
id: REQ-33
title: A shared dev module declares the requirement for any project
status: done
priority:
about: [practice, module, requirement]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
basis_scenarios: d7ef3de27cdaed2a
basis_design: 0f7f1eca429742c1
merged: main@6c2b5be54022
---

# REQ-33 A shared dev module declares the requirement for any project

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the first step split out of REQ-30).

Current state: the requirement work item is declared in the framework repository's own project extension, `loom-dev`, and is unavailable to other projects. Game projects have a separate set of threads and tasks.

Wanted: an upstream module, `dev`, declares requirements and can be enabled by any project. A project enabling only `dev` can take work from wanted to done using the same commands, and decides by a setting what acceptance runs at done. Dropping a requirement records who decided. This step leaves the framework repository on `loom-dev` and the game side unchanged; the framework repository switches to `dev` in REQ-36, after a version containing `dev` is released.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 详细解释一下REQ-33中放入dev和留在loom-dev的部分 (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)
- 2026-11-17 REQ-13 / REQ-15 的放弃原因一项，为了避免之后出错，你现在填一下desided_by吧，我刚刚只是为了回忆，现在的机制就够了，，放弃需求时不要把 drop_reason 也设为必填 角色为什么不能"两节拼一起"选 (b) 第 4 点听你的 为什么要开REQ365 (quantuzo)
- 2026-11-17 好的，废弃需求30,然后你可以执行剩余三个需求的场景编写吗，这是合理的吗 (quantuzo)
- 2026-11-17 结合当前实际实现，评审一下啊REQ-33 34 35的设计，你看看还有什么不合理或者是不周到的地方吗 (quantuzo)
- 2026-11-17 这几个需求的设计和场景设计都很有问题，你重新做吧 (quantuzo)
- 2026-11-17 req33只添加dev那game是怎么做的。为什么还保留了weave的概念，2听你的 (quantuzo)
- 2026-11-17 这是之前写了错误的设计的AGent对你的设计的评价，你看看，一定要小心不要完全听信它的，他经常容易看似合理的把事情做的不必要的复杂和防守，仅供参考 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Four approved scenarios run git commit -q -m first right after loom init --practice dev, but loom init already makes the initial commit, so the step fails with 'nothing to commit' before reaching anything REQ-33 adds. Options: (a) a human approves amending that setup line in the four files (e.g. drop it, or --allow-empty); nothing else changes and all four then pass; (b) change loom init to leave its files uncommitted (changes behavior every project relies on; not suggested). Suggest (a). → (a): delete the redundant 'git add -A; git commit -q -m first' setup line in the 4 scenarios (loom init already commits); no assertion changes. Decided by quantuzo.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Supersedes the earlier proposal in full.

**Invariant: how a piece of work goes from wanted to landed on main is the same for every software project, and lives in one upstream module, `dev`. Whatever is specific to a kind of project is configuration, or a later module that continues dev; never a second set of work items.**

1. **dev is today's loom-dev requirement, moved upstream.** Same kind, statuses, claim, two gates each bound to its own section, entries and their ledger/work-record split, defect landing, to-dos, developer role and entry guide. Section anchors and field names stay exactly as loom-dev's (including `@scenarios` / `scenarios_by`). Why: this repository's existing requirements must stay valid when it switches to dev (REQ-36).
2. **Everything dev says holds for any software project.** Template, role, entry guide, AGENTS text, rules, gate questions and to-do titles mention no Python, `scenarios/`, `scenarios/run` or engine source; "scenarios" means the acceptance criteria the human approved, in whatever form the project uses. Why: a project enabling dev must not be told to do Loom's own chores; those stay in loom-dev.
3. **Acceptance is a setting, its evidence comes from a program.** dev's `verify` command runs when a requirement enters done or a defect fixed: failure refuses with the output, success records the evidence in Results. When unset, done is allowed and Results records that no program checked it. Why: the absence of evidence must be visible, never look like a pass.
4. **Dropping a requirement records which human decided it** (`decided_by`, a human field), as defects already do.
5. **A role continues by name.** A later module's role of the same name appends to the earlier one, as the entry guide `loom` already does; the earlier declaration's frontmatter holds. Why: loom-dev and game-dev specialize the developer without a profile system.
6. **This step only adds dev and `loom init --practice dev`.** This repository stays on loom-dev until a released version contains dev: its engine and upstream modules come from the locked tag while project extensions come from the workspace, so enabling dev in the commit that adds it would stop `./loom` here. Approved scenarios don't change.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written from the approved plan, one file per planned item; awaiting approval of the files. Each runs in a project created by `loom init --practice dev` (core + dev only).

- scenarios/todo/dev-only-project-lands-a-requirement.py: a requirement goes wanted → both human gates → building → done as one commit on main, worked in the workspace the order returns, with the same commands as the framework repository; editing an approved Design brings back only the design card and editing approved Scenarios only the acceptance card; said lands in the ledger while thought, change and result land in the work record.
- scenarios/todo/dev-speaks-to-any-project.py: the scaffold, AGENTS.md, developer role, entry guide, requirement template and to-dos of a dev-only project mention no Python, `scenarios/` or `scenarios/run`.
- scenarios/todo/dev-acceptance-is-a-setting.py: a failing `verify` refuses done (and fixed) with its output and keeps the status; a passing one records its evidence in Results; with none set, done goes through and Results says no program checked it.
- scenarios/todo/dev-drop-says-who.py: dropping a requirement without `decided_by` is refused, an Agent can't supply it, a human can, and the ledger shows who.
- scenarios/todo/role-continues-by-name.py: a project extension's `developer` role continues dev's in `./loom role`, in an order's role text and in the role file generated for the harness, under dev's description and model.

