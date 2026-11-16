---
id: REQ-28
title: Acceptance stays fast as scenarios grow
status: wanted
priority: high
about: [scenario, acceptance]
owner: developer
design_by: quantuzo
scenarios_by:
from: []
created: 2026-11-14
updated: 2026-11-16
basis_design: 5707cb039e77f253
depends_on: [REQ-5]
---

# REQ-28 Acceptance stays fast as scenarios grow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: `scenarios/run` runs the 48 scenarios one after another, so a full run takes several minutes. Each scenario rebuilds its whole world from scratch. Every scenario builds the example project, though only 12 use it, and 21 each copy, initialise and set up a fresh framework repository; one simple framework scenario takes about 2.4 s, of which `loom init` is 0.35 s. The same code is also verified twice: `done` runs the full suite, and cutting a version (`./loom upgrade`) runs it again on an identical tree. Every new requirement adds scenarios, so this keeps growing. Nothing records how long each scenario takes or which ones have ever caught a regression, so a later decision about which scenarios matter most would be a guess.

Wanted: a full acceptance run stays short as scenarios accumulate, without weakening "it reaches done only when all scenarios pass". The facts needed for any later decision about splitting scenarios into tiers are recorded from now on.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 但是共用账本测试，不是反而是一个好的实践吗？因为实际执行就是共用账本，如果验收过程发现了冲突，反而是合理的吧 (quantuzo)
- 2026-11-15 我认为现在的设计是合理的，跨多次运行复用反而是不合理的，我们接下来打算落地需求5和需求28，你整体梳理一下，我们刚刚的聊天，帮我回忆一下，我看看怎么推进 (quantuzo)
- 2026-11-15 好的，帮我开一个独立的subagent，尽可能的给他同步需求背景，让它一起一次性做完需求28和需求5的设计 (quantuzo)
- 2026-11-16 需求28减少场景验收次数的设计是怎么样的，我感觉现在时序很有问题，我理解只需要验收一次，就是代码合并入main的时候，这个是不是标done的时候?这里有锁吧?如果验收失败则退回实现，这是合理的，在main上升级以及实现过程中先验收在合并的流程都感觉有点多余 (quantuzo)
- 2026-11-16 这个允许不开需求直接在main上修小问题的假设要去掉，这个不是一个好的实践。每个分支实现完成，执行合并main的动作，要带一把互斥锁，合并的过程中就在跑CICD，也就是我们的场景验收，完成后合并，释放锁，如果验收失败，也释放锁，回退到实现阶段修复，下次合并重新验收，这就是一个完整的发布流程，发布完成之后的升级命令，就能确保是在一个验收过的版本，这个时候的升级就不应该拦截了 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Which clean committed version may reuse full-suite passing evidence, and where is that evidence kept for upgrade? → Human decision: reuse program-recorded full-suite success only for the exact same clean commit, with source clean and commit unchanged at acceptance start, completion and reuse; cleanliness includes untracked source read by the runner. Store the result locally outside the repository. Dirty, partial, failed and interrupted runs produce no reusable proof; a changed commit or missing/invalid result triggers normal full acceptance. Accept a conservative miss after done creates a new commit. This resolves Q-1 only; the revised Design and executable Scenarios still need their own approvals.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### One acceptance result describes one complete version of the product

Acceptance keeps its existing obligation: a deliverable reaches done, or a version is cut, only after the full approved suite passes for the product inputs being accepted. Speed comes from removing repeated preparation and verification and executing independent work together. It does not come from skipping criteria, accepting a partial run, or allowing a different scenario's activity to satisfy an assertion.

Why: a faster result is useful only if it still answers the same acceptance question. Existing approvals and defect guards remain the coverage baseline.

### Each run owns its initial environments and their lifetime

Every invocation of `scenarios/run` captures the current workspace source once and owns a temporary area. Within that invocation, each required initial fixture (fresh game, populated example project, framework project) is constructed and prepared at most once, on first demand, and then treated as immutable. Scenarios declare which fixtures they need, so an unused fixture is never built. A scenario receives a cheap copy of prepared state, including the necessary Git refs, ledger state, ignored/generated preparation outputs and permissions; it does not repeat init, initial commits, tagging or setup just to reach the same starting point. Copies share no mutable Git metadata or writable files across independent worlds. Git worktrees are used when participants intentionally belong to the same repository, not as a substitute for an independent Git repository.

The initial environments are private to this invocation. Its workspaces, repositories and mutable caches are removed after children and services finish, including on failure or interruption. A later invocation constructs fresh environments from its own current source. No fixture, working directory or mutable test cache is kept for another invocation. A request for fixture state whose preparation failed fails explicitly; it never silently uses an older environment.

Why: setup cost should depend on the number of different initial environments in this run, not the number of scenarios. Starting each run afresh avoids the invalidation problem of long-lived test environments, as the human explicitly decided.

### The runner supplies environments; scenario code describes behavior

Checked fixture helpers belong to the runner infrastructure. A scenario declares its initial needs and requests prepared repositories or additional participants through those helpers. `framework()` becomes selection/allocation from the run's prepared framework fixture rather than copying and bootstrapping Loom again; its observable initial state stays the same. The helpers own placement, unique paths, cleanup registration and diagnostics. Scenario scripts do not implement a second copy/init/setup pipeline for ordinary fixtures. Setup for a custom practice or another deliberate initial state is declared and prepared through the same boundary.

Creating repositories, changing versions or simulating separate machines can itself be the behavior under test. Such a scenario explicitly requests the additional disposable locations it needs and executes the actual init/clone/upgrade operation being accepted there. Its identity distinguishes that tested operation from fixture preparation. The runner does not replace the operation with a prebuilt result and thereby stop testing it. Old helper contracts and each approved scenario's preconditions and assertions are preserved; any change to the meaning of an approved criterion is proposed to a human before implementation.

Why: centralizing ordinary preparation removes repeated work and accidental use of the developer's environment, while still allowing acceptance to exercise repository creation itself.

### Isolation follows the tested world; shared-ledger collaboration is deliberate

A test world owns the repositories, ledger refs, branches, tags, writable runtime state and participants needed for one acceptance question. Independent scenarios have independent worlds. Within a world, several participants may use worktrees of one repository and intentionally share its ledger, just as real development does. They have distinct execution identities and coordinated initial conditions, operations and final assertions. Expected contention (such as exactly one claimant succeeding) is checked explicitly; updates to different deliverables must all survive. Actors simulating different machines may instead use separate repository copies and synchronize, retaining the distinction between worktrees and machines.

An approved scenario's assumption of an empty ledger, REQ-1, a particular main tip or a version tag cannot be invalidated by an unrelated scenario. Existing scripts are not silently attached to one shared ledger and run in arbitrary order. Several scripts may form participants in one deliberately approved collaboration scenario, with a single completion decision for its world. The world may fail while other worlds continue. Reusing preparation does not require reusing mutable ledger history between otherwise independent criteria.

Why: the human correctly identified shared-ledger races as real behavior to accept. Defining the world makes such races meaningful evidence rather than confusion between incompatible starting conditions.

### Reuse REQ-5's workspace mechanism, keep acceptance scheduling here

REQ-5 prepares a work item's worktree through order/enter using ordinary Git operations. Acceptance helpers may reuse directly applicable Git functions from the workspace source; otherwise they allocate ordinary Git worktrees for deliberately shared-world participants. They do not require a general workspace framework, call a production order driver, or create artificial requirements to obtain directories. Framework acceptance continues to exercise the workspace source, while project commands within a fixture obey that fixture's own lock.

REQ-28 owns initial fixtures, independent-world copying, declarations of sharing, checked helper behavior, scenario scheduling and acceptance reports. REQ-5 owns the normal work-item entry and serial completion path, with one lock covering acceptance and landing; it does not migrate game branching or promise a reusable cross-practice workspace framework. `depends_on: [REQ-5]` retains the agreed implementation order: REQ-5 is accepted with the existing runner first, then REQ-28 adapts helpers and evidence reuse to the actual entry/completion behavior. It is not a requirement to build a new workspace abstraction. REQ-5 must not depend on REQ-28 for correctness.

Why: the two requirements share a small real capability without building duplicate worktree plumbing or turning test scheduling into development-order scheduling.

### Parallel execution is bounded, complete and attributable

`scenarios/run` schedules independent worlds concurrently with a positive `--jobs` limit, defaulting to the machine's available CPU count; `--jobs 1` provides the serial comparison. Nested runs inherit a bounded allocation rather than each expanding to the full machine count. A multi-actor world's participants share its allocation, so neither subprocess probes nor collaboration tests multiply concurrency without bound. Ready fixtures are prepared once before dependants proceed, including when several worlds request them together. A preparation failure is reported for every affected scenario and does not prevent unrelated worlds from running.

Each child receives its world-local paths, working directory, mutable cache/profile locations and the existing runner mark. Parent order identity and unrelated engine/session/Git environment are removed or explicitly controlled. Ports and service state are world-local; services started by a world are terminated before its files are removed. Immutable prepared inputs may be shared read-only. Children may finish in any order, but final PASS/FAIL diagnostics follow the existing stable scenario order and retain the scenario/checks headers and failing file, line, command, exit code and output. Every selected criterion gets a result; a failure does not stop unrelated criteria. The invocation succeeds only when all selected worlds and their required preparation pass.

Why: deterministic reporting and the existing full-suite condition are useful independently of execution order. Bounded ownership also keeps nested acceptance probes from exhausting the machine.

### Reuse a full passing result only for the same clean commit

The human's decision for Q-1 is to identify reusable acceptance by the exact commit ID. Only a full acceptance run on a clean, committed version can record reusable success for that commit. This requirement does not build a fingerprint or manifest system for arbitrary workspace states, a general runtime identity protocol, or an identity-extension mechanism for custom verify commands.

At the start of an eligible run, the runner identifies commit A and checks that the source it reads matches A and is clean. Cleanliness covers all files the runner actually reads or copies, including untracked nonignored source; ignoring untracked files, as the current release check does, is insufficient. For an eligible run, its immutable source snapshot comes from the committed version A. The runner checks again at completion that the source is clean and the commit is still A. A commit change, dirty source or an observed change during acceptance prevents reusable evidence. A dirty workspace may still run scenarios against its current workspace source and report their results, but that run cannot certify its HEAD commit for reuse.

Only the unfiltered full acceptance suite can produce passing evidence, after every selected criterion and its preparation has passed and both commit/cleanliness checks have succeeded. Named-scenario runs, partial results, failures, interrupted runs and dirty-source runs never produce such evidence. The full-suite runner owns this proof; a work-record sentence, a manually filled field, or an unrelated custom verify command is not proof that the full suite passed. No custom identity-contract system is introduced.

The program atomically records that commit A passed in a repository-scoped local store outside the repository, under the machine's Loom cache. It records the exact commit, successful full-suite completion and completion time, using a versioned record format so incomplete or incompatible records cannot become success. The store belongs to this machine's controlled acceptance environment; no cross-machine or arbitrary-runtime equivalence is claimed. Concurrent writers must not expose an incomplete record. Missing, malformed or invalid evidence causes a normal full run; deleting the store only loses an optimization. This remains Loom's trust-first model of program-produced local evidence rather than a defense against deliberately forged local files.

`done` and `upgrade` may reuse this evidence only when their target is still exactly A and the source they would accept is clean. Commit and cleanliness are checked at the point of use. Completion consumes evidence inside REQ-5's serial completion path; upgrade performs its own release checks, without assuming REQ-5 added a concurrent-release protocol. A miss runs acceptance normally; it does not fail merely because a cached result is absent. The command reports whether it ran or reused full acceptance. Evidence reuse retains no fixture, working directory or mutable test environment between runs.

Today's done path appends its own evidence to the work record and may then commit or squash into a new commit. A success for A is never relabeled as success for that new commit. If upgrade targets a different commit, or the source is dirty, A's evidence cannot be reused; the new clean commit must pass full acceptance itself. A conservative miss between done and upgrade is explicitly accepted. This requirement does not restructure publication merely to eliminate that miss.

Why: restricting reuse to the same clean committed source gives a simple, checkable boundary. It avoids repeated verification when that exact version already passed, while preserving fresh per-run environments and refusing to infer a new commit's acceptance from an earlier one.

### Record the cost and outcome; do not guess which criteria matter

Every invocation writes program-produced local records outside the repository for each selected scenario/world: the starting commit when available, source cleanliness and eligibility for commit-result reuse, pass/fail/interrupted/preparation-failed outcome, preparation/copy/queue/execution durations, run identity and total elapsed time. A dirty run's starting commit is context only, not a claim that this commit was accepted. Shared fixture preparation is counted once and reported separately so improvements are not hidden by moving time outside the scenario timer. Reports preserve results from failed and interrupted runs; their incomplete status cannot be mistaken for reusable success evidence. A verification-evidence hit is recorded as reuse, not as a newly executed suite.

The initial measured baseline is 59 passing scenarios in approximately 156 seconds on this machine; it is a comparison point, not a machine-independent time promise. Acceptance of the optimization must demonstrate one preparation per needed fixture per invocation, no preparation for unused fixtures, actual bounded overlap, stable complete diagnostics, fresh state in the next invocation, preserved existing criteria, reuse only for the same clean committed version, and no reusable proof from dirty, partial, failed or interrupted runs. Full-suite timing before and after is recorded on the same machine. The `# Checks:` links and observed failures remain available for a later human decision about suite organization.

Why: sustained speed requires evidence about where time is spent. It does not justify removing a criterion because it has not failed recently.

### Scope and the next human judgments

This requirement introduces no persistent test environments, tiers, changed-file selection, reduced full-suite obligation or wholesale merger of approved scenarios. A redundant assertion or script may be consolidated only with an explicit preservation of its defect/design guard and human approval of the changed acceptance criterion; consolidation is not required to deliver this acceleration.

This replaces the earlier REQ-28 design and therefore still needs human reconfirmation. The human has resolved Q-1 specifically in favor of reusing full-suite success only for the exact same clean commit, as described above; that decision does not confirm the rest of this revised design. After design confirmation, executable Python scenarios and their Scenarios listing must be written and approved. The coverage obligations above are design obligations, not a claim that those executable scenarios already exist or that building may start.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

