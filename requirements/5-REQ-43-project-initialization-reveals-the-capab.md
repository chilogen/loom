---
id: REQ-43
title: Project initialization reveals the capabilities a newcomer can use and helps choose them
status: done
priority:
about: [module, capability, init, discovery]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: [REQ-35]
created: 2026-11-20
updated: 2026-11-20
basis_design: 1309ee63ec7f237e
basis_scenarios: be50523f03976e38
supersedes: [REQ-34]
merged: main@191be0347e67
---

# REQ-43 Project initialization reveals the capabilities a newcomer can use and helps choose them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-20 from the prototype capability in game development, but required as a general initialization experience.

Current state: initialization selects a practice and enables only its base modules. Available optional modules are discoverable after the fact through ./loom modules, and loom.toml contains a comment pointing at that command, but the new user's initial path neither presents the capabilities relevant to the chosen practice nor helps enable them. For example, a new game repository starts on dev + game-dev while prototype, playtest-kit, asset-pipeline, perf-budget and release-assets remain disabled; a newcomer cannot benefit from a capability they do not know exists.

Wanted: when a project is initialized, the newcomer sees the capabilities available and relevant to the chosen practice, what each changes, and which are already enabled, and has an obvious path to choose or enable the ones the project needs. The experience is driven by module metadata rather than game-specific knowledge or a hard-coded list, remains useful as modules are added, and leaves the resulting selection explicit and reproducible in the project.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 游戏场景有原型模块，但是初始化仓库的时候不知道，所以没有初始化启用，没有达到开箱即用的效果；一个新用户肯定不知道哪些功能可用。这个问题本质上是通用问题，不要局限在游戏开发。 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 What should initialization do with capabilities relevant to the chosen practice: enable a practice-declared recommended set by default, ask interactively, or keep the base minimal and only print the catalog? Recommendation: apply a practice-declared default set non-interactively for out-of-box use, report the remaining relevant options, and offer explicit --with/--without overrides so the result is reproducible. → 采用实践声明的推荐集合：初始化时非交互默认启用，展示其余相关能力，并允许 --with/--without 显式覆盖。
- [x] Q-2 REQ-43 已批准的默认游戏初始化启用 prototype，与 REQ-34 Design 1 及其已批准场景 game-starts-on-dev.py 对默认 enabled 集合恰为 core/dev/game-dev 的判断冲突。是否由 REQ-43 仅替代 REQ-34 的这一部分，并把旧场景期望更新为包含 prototype？建议：是；这是 REQ-43 已批准行为成立并通过全量验收所必需的最小替代，REQ-34 关于 game-dev 建立在 dev 上的其余设计不变。 → 是。REQ-43 替代 REQ-34 中默认 enabled 集合恰为 core/dev/game-dev 的判断；game-starts-on-dev.py 对该旧集合的约束已经不合理，可以删除，而非继续维护。REQ-34 关于 game-dev 建立在 dev 上的其余设计不变。原话：是的，这个场景测试不合理了，甚至可以删除。（quantuzo）

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Confirmed by quantuzo after resolving Q-1: initialization non-interactively applies the practice-declared recommended set, reports the remaining relevant capabilities, and accepts explicit overrides.

1. **A practice declares its initialization catalog, while each capability describes itself.** Practice metadata names the optional modules relevant to that practice and marks the recommended subset. The named modules’ existing metadata supplies their summary, requirements and post-enable setup. The engine contains no game-specific names or capability list. Why: relevance and defaults are practice policy; what a capability does belongs to that capability, and a newly added module becomes discoverable by metadata rather than an engine change.

2. **Initialization resolves one explicit module selection before creating anything.** The practice’s scaffold and required dependency closure form the base. By default initialization adds the practice’s recommended capabilities; repeatable `--with <module>` and `--without <module>` overrides add or remove optional choices. The resolved set is dependency-validated before the destination directory is created, and contradictory or unknown choices are refused with the available relevant names. Why: the same command has the same result in interactive and automated use, and failure cannot leave a half-created project.

3. **Every initialization shows the newcomer the choice it made.** Output groups relevant capabilities as base, recommended/enabled, or available/not enabled, and shows each module’s summary plus any setup follow-up. It also prints the exact `loom enable <name>` path for capabilities left available. A catalog-only invocation can inspect the chosen practice without creating a project. Why: defaults provide out-of-box value only if they remain visible; omitted capabilities must be discoverable at the moment the newcomer chooses a practice.

4. **The generated project is the complete record.** `loom.toml` contains the fully resolved upstream module list, including defaults and command-line overrides, and the initial commit contains that file and the scaffolds of exactly those modules. No answer is stored only in prompts, local state or the initial output. Why: collaborators and later automation can reproduce and review the project’s capabilities from versioned project state.

5. **The ordinary module lifecycle remains unchanged.** After initialization, `./loom modules`, `./loom enable` and `./loom disable` keep their existing meanings; initialization reuses the same dependency and scaffold rules rather than introducing a second enable mechanism. Project extensions remain automatically enabled and are not presented as optional upstream choices. Why: initialization is the first view of the module system, not a parallel package manager.

6. **Compatibility is additive.** A practice with no initialization-catalog metadata keeps today’s base-only behavior and still initializes successfully; its available modules remain visible through `./loom modules`. Existing non-interactive commands remain valid; only practices that declare recommendations gain defaults. Why: custom practices need not migrate before they can initialize, while updated practices can offer the guided experience.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- init-reveals-recommended-capabilities.py — The bundled game practice enables prototype by default, presents every relevant capability and follow-up, and records the resolved modules explicitly.
- init-capabilities-come-from-practice.py — A custom practice drives the catalog and recommendations from metadata; inspection creates nothing and --with/--without produce the exact recorded selection.
- init-refuses-invalid-capability-selection.py — Unknown or contradictory choices and attempts to remove base modules are refused before creating a directory, while practices without the new metadata retain base-only initialization.

