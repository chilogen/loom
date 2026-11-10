---
id: REQ-1
title: Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs
status: done
priority: high
about: [practice, module, framework development, rule]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-12
basis_design: fc15974378375c68
basis_scenarios: 74519239e9f77c32
---

# REQ-1 Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

Currently developing Loom and developing games with Loom are two separate things. Game repositories have the ledger, deliverables, gates, claims, `./loom next`; the framework repository has hand-maintained files: `requirements/`, `design/`, `scenarios/todo/`, `sessions/`, plus a set of rules that only apply here (`.jitr/units/`). Both say the same thing — humans inject judgment, Agents do the work, what isn't posted doesn't count — but each did it separately:

- One thing in `requirements/` corresponds to a thread not yet finalized.
- A human confirming the design and approving the scenarios corresponds to the finalization gate; scenarios correspond to acceptance criteria.
- The thoughts, changes and results in `sessions/` correspond to a task's approach, evidence and the ledger's timeline.
- `Priority:` and `About:` plus `grep` correspond to `./loom next`.
- "Done only with no loose ends" should hold in game repositories too; right now only the framework repository's rules say it.

What's wanted: the framework repository is itself a Loom project. There's only one ledger (ledger, entry conditions, gates, claims, rules engine); framework development and game development differ in practice, each declared by a module. Rules that hold on both sides are written in one place only; only what's specific to framework development (acceptance criteria are executable scenarios; what's changed is an engine that gets installed into other repositories) stays in its own practice.

Priority: after "Changing one part of the engine doesn't require reading the whole engine first" (quantuzo, 2026-11-11); that was finished on 2026-11-12, so this can start.

To think through first:

- The engine no longer knows words like thread, task and build: swap core's declarations for another vocabulary and commands work as usual (scenario `practice-swapped`). But the core module is still always enabled and holds two kinds of things: what every project needs (general rules, adapters, the entry guide, ledger config like how long until a claim counts as interrupted), and the game-making practice (thread, task, build, two gates, six roles, three loops). The framework repository uses a different practice, so first decide which parts of core every project needs. Bootstrapping is the most direct test of "the engine doesn't know practices".
- The engine being changed also runs its own development flow: breaking it would block itself. The framework repository needs a locked version like game repositories.
- Which of the things tried out in the framework repository this time (done only with no loose ends, requirements with human-set priority, find by concept, standards in the repository rather than personal memory) should become Loom features is decided along with this work; don't patch both sides separately.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
quantuzo, 2026-11-12:

- (selecting "It has no scenarios yet: first write the design or scenarios for a human to approve." in `AGENTS.md`) "开始落地这个需求"

It didn't name which requirement. The first one in `requirements/` is this one, and its "Priority" line says it can start, so I took this one.

- (after I said `./loom` runs the locked copy, computed from a commit and not stored in the repository) "是不是提供一个安装，实际跑的是安装的那个版本也行，两个方案你觉得哪个更简洁"
- (after I changed my recommendation to writing `.loom/` into the repository like game repositories) "你选择第三个的唯一考虑只是和游戏仓库一样吗？如果是这样的话我不同意，我们应该想一个最完美的方案，如果和游戏仓库不一样，那就把游戏仓库改成一样，这个也算是loom build on loom的职责范畴"
- (after I said the engine is found by the lock, fetched if missing, with `./loom upgrade` as the only entry for maintaining versions) "其余部分我都没有异议， 1-high-readable-page.md 那句".loom/ 拷进游戏仓库就能跑改了吧，做完后我将开一下新的会话进行具体实现"
- (another session, scheduled for 15:10 Beijing time) "定一个定时任务，北京时间3.10分，执行这个需求的落地"
- (after I said I hadn't written a separate design and listed a dozen-odd findings from turning it into scenarios) "你说的这些，和我原本的脑子中的内容已经复杂了很多，导致我无法理解，有一种可能是你做复杂了，当然也可能是我不懂，跟我解释一下吧，你也反思一下"
- (after I suggested three steps, each with a set of scenarios to approve) "如果说清楚了，我还是希望你一次性做完的，现在是不是你搞不清楚，真实的core应该只包含哪些呢？如果是这样，当前我也不知道core有哪些，你应该完整的列举给我做决定。不是的话你再解释，你要把我当小白，这是vibe coding项目，我并不理解太多细节"
- (after I listed what core keeps, moves and deletes, with suggestions for four borderline items, said I'd decide naming and file locations myself, and asked them to reply on three things) "清单同意，八个场景批，场景待批不加"
- (after I said the code was done and all twenty-one scenarios pass, with setting up the ledger and posting, deleting `requirements/` and `sessions/`, and two commits left, all local without pushing, and asked how to proceed) chose "全部做完"

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
See all of `design/project.md` (related: `design/engine-words.md` "Ledger words belong to the engine", "core has no private channel").

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- `scenarios/practice-swapped.sh`: a project with only core enabled has no practice, and commands work as usual; then enable another practice (manuscripts, editorial desk, to press, written as a project extension), every ./loom command works as usual, and there are no threads, tasks or builds anywhere
- `scenarios/init-with-practice.sh`: whichever practice is chosen when creating a project, the scaffold and AGENTS.md come from that practice; not choosing gives the game-making practice, choosing another gives none of the game stuff
- `scenarios/engine-by-lock.sh`: a new project has no copy of the engine, only a one-line lock; each machine fetches by the lock once and can refetch if lost; another checkout uses the same version; upgrading is a one-line change to the lock
- `scenarios/framework-own-engine.sh`: the framework repository is itself a Loom project: its lock points to one of its own commits; if the engine in the workspace breaks, ./loom answers as usual; the new one is used only after the lock is changed
- `scenarios/requirement-to-done.sh`: a requirement in the framework repository goes from wanted to done: starting is claiming, visible from other branches; without a human confirming the design and approving the scenarios it can't go to building; if the design changes after confirmation it must be confirmed again; it can't be done until all scenarios pass
- `scenarios/no-loose-ends.sh`: a deliverable with unresolved entries can't enter a finished status; resolving them, or writing their destination (another deliverable), allows it. Same for every practice, checked by the engine
- `scenarios/priority-by-human.sh`: humans decide what goes first: an Agent can't fill priority; once a human sets it, ./loom next sorts by it and unset ones come after
- `scenarios/find-by-concept.sh`: a deliverable states which concepts it's about; asking ./loom by concept finds the related ones; when creating, existing ones with the same concept are listed on the spot

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

