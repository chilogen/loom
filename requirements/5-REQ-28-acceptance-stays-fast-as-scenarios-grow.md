---
id: REQ-28
title: Code is accepted once, when it lands, and acceptance reaches nothing outside the machine
status: done
priority: high
about: [scenario, acceptance]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-14
updated: 2026-11-17
basis_design: dfc645a016c20855
depends_on: [REQ-5]
basis_scenarios: 06d15ffbd8017c3c
merged: main@c23e7ea38f85
---

# REQ-28 Acceptance stays fast as scenarios grow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14; narrowed 2026-11-17.

Current state: a full `scenarios/run` of 71 scenarios takes about 2–4 minutes. It took about 32 minutes until 2026-11-17: almost all of it was jitr asking a remote model, on every framework scenario's `./loom setup`, whether rule pairs conflict — with a stale key that was rejected every time. jitr no longer re-checks an unchanged pack, caches answers and stops calling a backend that rejects the key, and the stale key is gone from the shell; so speed is no longer the problem. What remains: the same code is accepted twice — once when it lands (`done`/`fixed`) and again when a version is cut (`./loom upgrade`) on the identical tree; and acceptance still inherits whatever model keys the shell has, so with a valid key it would call a remote service again from inside the scenarios.

Wanted: code is accepted once, when it lands on main; cutting a version on a landed commit doesn't run the suite again. Acceptance depends on nothing outside the machine.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 但是共用账本测试，不是反而是一个好的实践吗？因为实际执行就是共用账本，如果验收过程发现了冲突，反而是合理的吧 (quantuzo)
- 2026-11-15 我认为现在的设计是合理的，跨多次运行复用反而是不合理的，我们接下来打算落地需求5和需求28，你整体梳理一下，我们刚刚的聊天，帮我回忆一下，我看看怎么推进 (quantuzo)
- 2026-11-15 好的，帮我开一个独立的subagent，尽可能的给他同步需求背景，让它一起一次性做完需求28和需求5的设计 (quantuzo)
- 2026-11-16 需求28减少场景验收次数的设计是怎么样的，我感觉现在时序很有问题，我理解只需要验收一次，就是代码合并入main的时候，这个是不是标done的时候?这里有锁吧?如果验收失败则退回实现，这是合理的，在main上升级以及实现过程中先验收在合并的流程都感觉有点多余 (quantuzo)
- 2026-11-16 这个允许不开需求直接在main上修小问题的假设要去掉，这个不是一个好的实践。每个分支实现完成，执行合并main的动作，要带一把互斥锁，合并的过程中就在跑CICD，也就是我们的场景验收，完成后合并，释放锁，如果验收失败，也释放锁，回退到实现阶段修复，下次合并重新验收，这就是一个完整的发布流程，发布完成之后的升级命令，就能确保是在一个验收过的版本，这个时候的升级就不应该拦截了 (quantuzo)
- 2026-11-16 upgrade 留一个便宜的检查。不直接改main这件事怎么加，git commit 不能在main上吗，还是不能merge to main，或者main merge feature. 因为现在只是我一个人开发，确实是在本地合并main之后再推送远端的，感觉这个判断很难做也没必要 (quantuzo)
- 2026-11-17 REQ 28的问题，在修复完成JITR后，设计师不是需要改动，因为需要优化的目标变了，现在可能不需要并行，场景验收也可以执行的很快 (quantuzo)
- 2026-11-17 是的改一下吧，这样的话这个需求就很小了吧，一个弱模型也能完成开发 (quantuzo)
- 2026-11-17 好的直接代替我批准这些设计和场景 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Which clean committed version may reuse full-suite passing evidence, and where is that evidence kept for upgrade? → Human decision: reuse program-recorded full-suite success only for the exact same clean commit, with source clean and commit unchanged at acceptance start, completion and reuse; cleanliness includes untracked source read by the runner. Store the result locally outside the repository. Dirty, partial, failed and interrupted runs produce no reusable proof; a changed commit or missing/invalid result triggers normal full acceptance. Accept a conservative miss after done creates a new commit. This resolves Q-1 only; the revised Design and executable Scenarios still need their own approvals.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### Acceptance keeps its obligation

A deliverable lands, and a version is cut, only on code that passed the full approved suite. Nothing here skips a criterion, accepts a partial run, or splits the suite into tiers.

### One acceptance per landing; cutting a version doesn't accept again

main changes only by landing. A requirement's or a defect's branch reaches main through the completion entry (REQ-5): it takes the completion lock, the branch must already contain the latest main, the full suite runs on exactly that, and only when it passes is the branch squashed onto main; then the lock is released. A failed acceptance releases the lock too, lands nothing, and leaves the item in implementation; the next attempt accepts afresh. That is the whole release path, and acceptance happens in it once.

So a commit landed on main is a version that was accepted, and `./loom upgrade` cuts a version there without running the suite again: loom-dev's `release` acceptance hook is removed. In its place upgrade makes one cheap check, running no scenario: the commit it would cut a version on is one landed by the completion entry. If it isn't, upgrade refuses and says to land the change as a deliverable.

Fixing something directly on main without a deliverable is no longer part of the practice — a small problem is a defect (FIX), which lands the same way; the sentence allowing it leaves the practice's AGENTS text. Nothing stops a commit or merge on main at the moment it is made: no rule guards git there. A landing that follows such a commit accepts it along with everything else, since the branch contains the latest main; one left at the tip is caught by upgrade's check.

No acceptance result is stored or looked up. The developer's own full run before submitting is not a step of the flow; while building, the scenarios at hand are run by name.

Why no guard on main: telling a landing from a hand commit, a local merge or a merge of main into a feature branch at the moment of the git command is hard to get right, and with one developer merging locally before pushing it isn't needed; the check at upgrade covers the only case that matters (quantuzo, 2026-11-16).

Why: the completion lock already makes "what was accepted" and "what is on main" the same thing, so a second run at upgrade verifies an identical tree (quantuzo, 2026-11-16). This replaces the earlier decision to reuse results per clean commit (Q-1).

### Acceptance reaches nothing outside the machine

`scenarios/run` removes model credentials (`TYPESAFE_API_KEY`, `OPENAI_API_KEY`) from the scenarios' environment, as it already removes the developer's session and order variables. Each scenario's `./loom setup` then attaches the rules pack without asking a remote model about rule conflicts.

Why: a scenario accepts Loom's behaviour, not a model's answer about Loom's rules; a result that depends on a network service and spends the developer's quota on every run is neither reproducible nor wanted (quantuzo, 2026-11-17).

### The run says how long it took

Each PASS/FAIL line carries the scenario's seconds, and the run ends with the total. Nothing is stored.

Why: the 32-minute runs went unexplained for days; a number on every line makes the next such cost visible at once.

### Scope

This replaces the earlier REQ-28 design: building each fixture once per run, running scenarios in parallel, worlds sharing a ledger, and per-run records outside the repository are all dropped. They answered a cost that turned out to be jitr's model calls, now gone (quantuzo, 2026-11-17).

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Two new scenarios, and adjusted candidates of three approved ones. None approved yet; Approved headers are empty. Run only through scenarios/run.

- `scenarios/todo/upgrade-after-landing.py`: a version is cut on a commit that landed, without running the scenarios again; a commit made straight on main can't be cut, and the refusal says to land it as a requirement or a defect; a later landing accepts that commit along with its own work, and a version can then be cut on it. Against unfixed source: FAIL — upgrade cuts a version on the hand commit.
- `scenarios/todo/acceptance-self-contained.py`: scenarios/run gives the scenarios no model credentials from the shell that started it, and says how long each scenario took and the whole run took, for a passing and a failing scenario alike. Against unfixed source: FAIL — the shell's TYPESAFE_API_KEY reaches the scenario.

Approved scenarios that cut a version on a commit made straight on main, which this requirement refuses (candidates in scenarios/todo/ under the same names; the originals are untouched until approved):

- `lock-latest-version.py` — acceptance meaning changes: the engine change, the unassembled generated-files change and the revert each land as a requirement instead of being committed straight on main; the step "with the scenarios failing, upgrade is refused" is removed, because upgrade no longer runs them — refusing a commit that didn't land is guarded by upgrade-after-landing.py instead. The header says "a commit that landed (its scenarios passed when it landed)" instead of "a commit where all scenarios pass". Every other assertion stays: no VERSION file, an annotated tag with no extra commit on main, the generated-files refusal, the tag's basis mentioning scenarios, another machine using it once it has the tag, rollback as a new tag.
- `framework-own-engine.py` and `page-follows-lock.py` — setup only: the engine change before `upgrade` lands as a requirement instead of being committed straight on main. Assertions unchanged.

All three candidates pass against the current source, so they hold before and after the change. `python-only-through-run.py` matches `PASS probe` as a substring and is unaffected by the seconds added to the line.

