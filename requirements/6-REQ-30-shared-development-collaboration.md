---
id: REQ-30
title: All projects share development collaboration; game pipelines are project capabilities
status: dropped
priority: high
about: [practice, workflow, branch, order, module, acceptance]
owner:
design_by: quantuzo
scenarios_by:
from: [REQ-1, REQ-27]
created: 2026-11-15
updated: 2026-11-17
basis_design: 7d9cf7a14bb8728f
decided_by: quantuzo
---

# REQ-30 All projects share development collaboration; game pipelines are project capabilities

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
The framework repository currently develops Loom through loom-dev and the generic enter/merge mechanism. Game projects use a separate set of threads, tasks, branches and completion procedures through weave and branching. Although both share the ledger and orders, entering branches, preparing workspaces, merging and recovering from conflicts still work differently. The user is about to start a Unity game project and wants the same branch management, ledger queries and collaboration handoffs as when developing Loom, and questions why game projects need a separate collaboration system.

All projects should reuse the same development collaboration capabilities: work items and their basis, orders and claims, branches and workspaces, dependencies and blockers, review, handoff and takeover, validation and merging, and traceable ledger and code history. Game projects should not implement these mechanisms separately. The role of weave/branching as a separate collaboration system needs reconsideration; shared capabilities should replace duplicate implementations. Framework development should also use these shared capabilities.

Game projects address product production and acceptance: Unity asset imports, compilation, tests, screenshots, performance collection, builds, prototype tuning, playtesting and experience confirmation. Through the shared collaboration mechanism, projects link work items, execution versions, check evidence, artifacts and necessary human judgments. Project pipelines may differ, while collaboration guarantees and basic operations should be consistent. Prototypes, six-role divisions, thread/task hierarchies and branch merge targets should not automatically become mandatory for every game project. The framework repository's source rules, scenario acceptance and engine release constraints belong to its own project.

The design must clarify the boundaries between collaboration, project workflows and production pipelines, and where existing game capabilities are retained. Removing duplicate collaboration implementations must not mean removing useful prototype, playtest, asset and performance capabilities, or hardcoding the entire loom-dev workflow for every project. Whether to retire existing modules, how to extract shared capabilities and how to migrate remain subject to design confirmation.

Related: REQ-1 (shared engine and practice boundaries), REQ-27 (branches and a unified entry command), REQ-5 (parallel orders and workspace/release coordination), REQ-26 (active handoff), REQ-4 (role and claim eligibility). This requirement defines the ownership of shared collaboration and project pipelines; it does not change these requirements' priorities or duplicate their capabilities.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 为什么游戏开发这边单独定一套呢，我们能不能把游戏项目的这套独立的内容全部废弃，loom本身解决的是开发协作问题，游戏项目要解决的事管线问题，这两个问题是重叠还是独立的 (quantuzo)
- 2026-11-15 帮我记录一个需求 (quantuzo)
- 2026-11-16 放上游模块，game-dev 只做薄增补，不保留线程集成分支，不做迁移，游戏开发模块名用game-dev。先把这些写到账本设计中吧 (quantuzo)
- 2026-11-16 共享默认有哪些关卡可以带 (quantuzo)
- 2026-11-16 带两关，现在loom也是这两关，一起通过就好了听你的建议带前两个，加上丢 (quantuzo)
- 2026-11-16 dev，同时我确认设计，你写场景提案吧 (quantuzo)
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 需求30现在是一个空需求吗，只是指引到了三个子需求？ (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Which human gates should the shared development module include by default? → Confirm design and approve acceptance, which may be passed together; record who decided to drop a requirement (quantuzo)
- [x] Q-2 Should game-dev include a gate confirming that someone has played it, or should that belong to the playtest module? → Do not include it by default; result confirmation and triage belong to the playtest module and are present only when it is enabled (quantuzo)
- [x] Q-3 Name of the shared development module (provisionally development) → dev (quantuzo)
- [x] Q-4 拆出 REQ-33/34/35 后，REQ-30 如何收尾？选项 A：仅保留总体设计与历史，由人决定丢弃原实施项并注明工作由三项承接；选项 B：继续作为独立可验收需求，先补明确的总体验收与完成条件。当前不自动关闭、不增加新状态。 → 采用 A：废弃原实施需求，保留总体设计和历史，工作由 REQ-33、REQ-34、REQ-35 承接（quantuzo）

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Direction established by quantuzo in conversation on 2026-11-16: put the shared parts in an upstream module, keep `game-dev` a thin addition, retain no thread integration branches, and perform no migration. The shared defaults include design confirmation and acceptance approval, and dropping a requirement records who decided. The shared module is named `dev`; the game addition is named `game-dev`.

### One essential distinction

Collaboration and pipelines are independent concerns. Collaboration answers "who is doing what, on what basis, where, and how it lands on main"; this stays the same across projects. A pipeline answers "how this product is made and how we know it is good"; this varies by project.

The current overlap is historical: `branching` was written before the engine managed branches, leaving two implementations of the same thing after REQ-27. `weave` bundled the shape of work items, workflow defaults and game production capabilities into one practice.

### One shared development module, used by Loom itself

Extract the reusable parts of `project/extensions/loom-dev` into upstream module `dev`. It declares requirements (wanted → building → done), claims, work record entries and the default developer role, and extends core defects with branching and landing behavior. Framework and game repositories enable the same module. The engine still does not know the word "requirement".

Why a module rather than core: the first principle in `design/project.md` remains intact, and core defects already follow this pattern: core declares them, and practices add behavior through extensions.

### No module manages branches, workspaces or merging

These belong exclusively to the engine. Modules may declare which status triggers a merge, its target, and answer questions at the moments provided by the engine.

Why: this invariant prevents a second collaboration implementation from growing back; the module that houses requirements does not.

### Threads become requirements; remove the task hierarchy

When a piece of work is large enough to need parallel development, split it into mutually dependent requirements, each landing on main. The only merge target is main; there are no integration branches.

Why: `design/weave.md` itself says a thread is only one session in size, and REQ-27 limits parallelism to separate requirements. Merging tasks into a thread branch is the sole reason for `branching` to exist.

### Removing a feature is new work

To remove something already landed, open a new requirement and use `supersedes` to point to the requirements it overturns. It still needs human confirmation and lands as one commit on main. Find candidates with `./loom trace`. REQ-32 provides both mechanisms.

Why: deciding against something halfway through and deciding to remove it after completion are the same kind of work, encountered in every project. Thread branches cover only the narrowest case: abandoning work before any of it reaches main. Prototypes address uncertain directions first: they stay on the requirement's own branch and do not enter main before design confirmation.

### Project workflows extend work items rather than introduce another set

Projects use existing extension channels to declare three things: what humans must judge before work starts, what evidence completion requires, and whether work needs separate roles.

`loom-dev` stays in the framework repository's project extensions, retaining only executable scenario conventions, `scenarios/run` acceptance, engine source rules and release hooks.

`game-dev` is an upstream module because several game repositories share it. It contains only game repository scaffolding, the game project introduction in `AGENTS.md`, and guidance such as "humans judge only what can be played". It declares no work items, includes neither six roles nor three loops, and does not require prototypes or playtesting.

Why: retiring `weave` leaves new game project scaffolding needing a home. Once that home includes a workflow, however, it becomes mandatory again.

### Two shared default gates; record who decided to drop work

A requirement passes two gates from wanted to building: confirm design (is this what we want, and why do it this way?) and approve acceptance (what counts as done?). Each has its own basis, and one sentence may approve both. Changing one basis requires passing only that gate again. Dropping a requirement records who decided, as with defects.

The project chooses the form of acceptance. The shared module requires only a section stating what counts as done and human approval of it. The framework repository requires Python files in `scenarios/` and a full passing run. A game project may use automated checks alongside a description of how playing a particular scene should feel.

Human confirmation of results before completion and triage of playtest feedback are not shared defaults. They belong to the playtest capability and exist only when it is enabled. Experience confirmation may happen once per requirement or in a combined playtest of a build; the project decides.

Why: humans confirming what to build and what counts as done before work starts applies equally to games, and matches the current Loom development experience. Requiring Python scenarios and a full passing run belongs to the framework repository itself. Keeping the gates separate avoids having to reconfirm everything whenever either basis changes.

### Pipelines connect to collaboration at only four existing points

Workspace readiness (import assets, install dependencies); conditions for entering a status (compilation, tests, performance, with evidence produced by programs); human gates (playtesting, experience confirmation); and the pipeline's own deliverables (builds pointing to commits on main).

Build and playtest records identify the exact source version, and human observations identify the version actually played. Later changes do not inherit earlier judgments. The engine adds no pipeline concepts, pipeline language, scheduler or artifact platform. Choosing Unity does not add build, screenshot or playtest steps to every requirement.

Why: attaching checks to these points rather than workflow steps ensures they run however the workflow changes. `design/weave.md` already says this about warp.

### Remove duplication; retain capabilities

- `branching`: retire entirely. Workspaces and preparation belong to the engine (REQ-5); the engine already archives dropped branches. Move the "main accepts only loom merges" rule to core. Release tags follow builds.
- `weave` threads, tasks, six roles, three loops and decisions: remove.
- `weave` scaffolding and game guidance: move to `game-dev`.
- `weave` prototypes (directories, tuning records, the rule prohibiting references to prototypes): a standalone capability module attached to requirement refinement, not a status.
- `weave` builds, feedback, triage gate and `report`: combine with `playtest-kit` into one playtest capability; feedback leads to requirements or defects.
- `asset-pipeline`, `perf-budget`, `release-assets`: retain, attaching their hooks to the four points and removing dependencies on the old collaboration practice.
- `loom-dev`: move reusable parts upstream to `dev`; keep the rest in the framework repository.

Why: collaboration is duplicated; prototypes, playtesting, assets and performance are real problems game projects need to solve.

### No migration

Go directly to the final state. Rewrite example data in `modules/weave/examples/` directly; retain no old thread or task IDs.

Why: `loom-dev.from-scratch` requires no migrations or compatibility before the first game project joins, and the upcoming Unity project is the first.

### Boundaries

REQ-32 provides supersession links and `trace`. REQ-5 provides workspaces and serialized completion; retiring `branching` depends on it landing first. REQ-28 covers acceptance speed, REQ-4 role and claim eligibility, REQ-26 active handoff, REQ-12 provenance (including review), and REQ-6 warp. This requirement neither duplicates their implementations nor assumes they already exist. A Unity module is simply a capability module using the four points, to be covered by a separate requirement.

### Verification

- The same script (create requirement → take order → complete) works in both a framework-style project and a game project, differing only in enabled modules.
- No module contains git operations for branches, workspaces or merging.
- A game project can complete a requirement without enabling prototype or playtest modules.

### Unverified

- A large feature split into requirements that land on main separately leaves a partial feature on main between merges. Checks must ensure that "everything on main can be built"; this has not been tried in a real project.
- The overall approach has not been used in a medium or large game project.

### Clarification after splitting into REQ-33/34/35 (proposal, 2026-11-17)

This record retains the overall motivation, architectural boundaries and decision history; implementation and executable acceptance are split into REQ-33 -> REQ-34 -> REQ-35 (REQ-35 also depends on REQ-5). It does not currently have independent scenario files. Its lifecycle after the split is unresolved; do not infer done, dropped or an approved aggregate gate from the children or this refinement request.

Project selection uses existing init/configuration: dev-only software uses --practice dev; game creation uses --practice game-dev and the new default, with dev dependency enabled in one invocation; this framework uses dev plus its local loom-dev extension. Existing repositories read their committed configuration. Daily commands stay shared. No source-type autodetection, new profile command or profile inheritance mechanism.

REQ-33 now specifies shared vs framework-only roles, templates, records, gates, defect extensions and declared writable scope. REQ-34's reviewed acceptance plan preserves generic custom practices, negative cases, dual-gate identity and ledger/source checks, adds temporary legacy fixtures and the REQ-5 run-is-retired case. REQ-35 retains useful capabilities and removes legacy-only fixtures only with approved retirement; its missing behavioral scenarios remain preparation work, not approval already given.

These refinements are awaiting human confirmation and scenario approval. The earlier design_by value is historical and does not approve this revised basis.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
This requirement is implemented in three steps, with acceptance defined by each step's own scenarios:

- REQ-33: extract shared module dev and use it in the framework repository
- REQ-34: make dev and game-dev the defaults for new game repositories, and move scenarios onto them
- REQ-35: retire weave and branching; make prototypes, playtesting and other capabilities optional (depends on REQ-5)

This requirement has no scenario files of its own. The four original proposals on branch `REQ-30-shared-development-collaboration` have been distributed among the three requirements above.

