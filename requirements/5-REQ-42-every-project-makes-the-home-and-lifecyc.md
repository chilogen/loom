---
id: REQ-42
title: Every project makes the home and lifecycle of its acceptance scenarios explicit
status: done
priority:
about: [scenario, acceptance, ledger, workspace]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: [REQ-34]
created: 2026-11-20
updated: 2026-11-20
basis_design: 24bc24cb7359c8ed
basis_scenarios: 2454407908c6c7e9
merged: main@9595a4158214
---

# REQ-42 Every project makes the home and lifecycle of its acceptance scenarios explicit

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-20 from thinking about game development, but required as a project-independent contract.

Current state: dev asks a human to approve a requirement's Scenarios section and tells an Agent to list each scenario by file name alone, "in the form this project accepts work". It does not require that form to name where executable or otherwise materialized scenario artifacts live, whether they belong to the shared ledger or the code history, when they move, and what reaches main. loom-dev supplies that missing convention only for this repository: the approved meaning/list is in the ledger, while Python implementations start in scenarios/todo/, move to scenarios/, and land on main with the requirement. A new project can therefore leave an Agent to invent a location and lifecycle.

Wanted: every practice or project using scenario approval exposes one unambiguous scenario-storage contract before an Agent writes a scenario. The contract distinguishes the human-approved basis that collaborators must act on immediately from any executable/materialized artifact that travels with code, names the latter's directories and lifecycle, and says what is present in the ledger, a requirement workspace, and main. Generated guidance and the acceptance command agree on that contract, so a fresh project cannot silently choose its own placement.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 游戏的场景文件没有指定放在什么地方，可能会被 Agent 放到需求分支中然后合并回 main，而不是像当前框架项目一样维护在 ledger 中；总的来说就是没说清楚该放哪里。这个问题本质上是通用问题，不要局限在游戏开发。 (quantuzo)
- 2026-11-20 我认为这三种方案都不太合理，应该是有一个插件，就类似prototype一样，比如unity_asset，由unity_asset决定怎么管理资产，我们现在有这种方便，而且简单的增加插件的方案吗？ (quantuzo)
- 2026-11-20 第三方安装器是什么？直觉告诉我不需要，但是没有的话，插件是怎么管理以及注册的，以及用户使用loom的时候，怎么知道有哪些插件可用？ (quantuzo)
- 2026-11-20 prototype、asset-pipeline、release-assets、playtest-kit、unity-scenarios 这几个都是负责什么功能的？“注册”是声明式发现，不是执行一次注册命令后写入某个全局数据库，是不是会加重 loom 命令执行的负担，每次都要扫描全部，而且没有固定锚点的吗？一个插件是怎么起作用的？我理解的插件机制，是能够在系统的一些定义好的 hook 点产生影响，但是 loom 当前的插件好像不是这样的。 (quantuzo)
- 2026-11-20 好的，这一版你的理解正确了，我没有问题，同意。 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Should the generic invariant keep the current framework split: the human-approved scenario meaning and list are ledger facts, while executable/materialized scenario artifacts live in the requirement workspace and land on main; or should those artifacts themselves live in the ledger? Recommendation: keep the split, because executable artifacts must version with the code they accept, and make it explicit rather than treating the framework repository as a special case. → 同意分层：人类批准的场景行为和稳定引用保存在 shared ledger；可执行或物化制品由场景 provider 管理，在需求工作区中与产品一起版本化并随落地进入 main，不放入 ledger。 (quantuzo)
- [x] Q-2 Who declares the concrete artifact directories and lifecycle: the dev practice, each project in loom.toml, or an acceptance capability module? Recommendation: the acceptance capability/project declares them in machine-readable configuration, while dev only requires that a contract exists; a practice scaffold may supply the default. → 由一个启用的场景/验收插件声明和执行场景制品的存储与生命周期，类似 prototype 或 unity-assets 对自身制品负责；dev 只保留场景批准门并要求插件把合同暴露给指导和校验，不直接规定目录。项目通过启用插件来选择方案。 (quantuzo)
- [x] Q-3 Should the scenario-provider protocol follow DeepSeek Harness’s capability-seam shape: dev declares and consumes one stable scenario service; provider modules implement it; dependencies name the capability rather than a concrete module; duplicate single providers are refused, while multiple implementations require an explicit composite provider? Recommendation: yes — this solves ordering and conflict at the interface boundary instead of accumulating pairwise conflicts. → 同意采用 capability seam：dev 声明并消费稳定的 scenario service，场景模块提供实现；依赖指向能力而不是具体模块；单 Provider 冲突直接拒绝，需要多个实现时由显式 composite provider 组合。 (quantuzo)
- [x] Q-4 Should REQ-42 also add third-party plugin installation, version compatibility, trust approval and rollback like DeepSeek Harness’s plugin manager, or stop at the scenario capability seam and leave distribution to another requirement? Recommendation: keep REQ-42 at the seam; installation/trust is valuable but independent and much larger. → REQ-42 不增加第三方插件安装器；插件来源保持为 loom.lock 固定的上游模块或项目 Git 中的 extensions，安装、远程分发、版本兼容与信任若未来需要则另立需求。 (quantuzo)
- [x] Q-5 Should Loom formalize module activation anchors alongside the scenario capability seam: engine-owned hook/service definitions are declared and validated; modules may contribute only to known hooks or explicitly declared custom hooks; ./loom modules shows each contribution and whether it is active, waiting or invalid? Recommendation: yes — retain declarative discovery, but make typos and missing anchors impossible to ignore. → 同意正式化插件激活锚点：引擎声明并校验 hook/service 定义，插件只能贡献到已知 hook 或显式声明的自定义 hook；./loom modules 显示贡献的 active、waiting 或 invalid 状态。 (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Confirmed by quantuzo after resolving Q-1 through Q-5.

1. **Human judgment and executable artifacts are separate records.** A requirement's Scenarios section and a defect's Guard section remain shared ledger facts stating the behavior the human approved. A provider may materialize that meaning as executable or otherwise stored artifacts; those artifacts version with the product through the requirement workspace and main, not through the ledger. Approval binds the stated behavior and stable provider reference, not a draft directory. Why: judgment must coordinate all workspaces immediately, while executable acceptance must be reproducible at the product commit it accepted.

2. **Loom keeps declarative module discovery, with fixed sources and no registration database or third-party installer.** The Loom version pinned by `loom.lock` supplies upstream `modules/*/module.toml`; the project supplies committed `project/extensions/*/module.toml`. `loom.toml` selects upstream modules and project extensions remain automatically enabled. Registry reconstructs this versioned truth on each command; it does not maintain a second mutable registry. REQ-43's practice catalog and initialization choices reveal relevant modules, and `./loom modules` remains the post-init inventory.

3. **A capability seam has an explicit definition, providers and consumers.** A defining module names the stable capability contract and its cardinality. Provider modules implement that contract; consumers depend on the capability rather than on a concrete module name. Registry resolves the capability graph before assembling behavior: a missing required provider waits/refuses with its consumer named; duplicate providers for a single-provider capability are invalid; multiple implementations are used only through an explicit composite provider; cycles are invalid. Module order in `loom.toml` is not dependency or conflict policy.

4. **`dev` defines and consumes the scenario capability; an enabled scenario provider owns materialization.** `dev` retains the design/scenario human gates but prescribes no directory, format, movement or runner. The scenario contract exposes how the approved ledger entry identifies a scenario; whether artifacts exist; their state in the requirement workspace before and after implementation; what reaches main; which movements preserve approval; and which hook or command accepts them. With no provider, the resolved behavior is ledger-only and Agents are explicitly forbidden to invent artifacts. At most one scenario provider is active unless a composite provider deliberately combines others.

5. **Hook points are declared contracts, not unchecked strings.** Engine-owned lifecycle points are declared once with their moment, inputs, answer mode and failure semantics. A module may contribute only to a known hook, or first declare a namespaced custom hook. Unknown and misspelled points are invalid. Existing declarative contributions (kinds, entries, gates, inbox, commands, extends and writable scopes) remain first-class extension anchors; runtime hooks are one anchor kind, not the whole module system.

6. **Activation is inspectable.** `./loom modules` shows every module's source, enabled state, provided and consumed capabilities, hook and declarative contributions, and whether each is `active`, `waiting` or `invalid`, with the missing provider, duplicate owner, cycle or unknown anchor named. `loom check` reports the same contract failures. Initialization shows the practice-relevant subset through REQ-43. This makes “why does this plugin act here?” answerable without reading engine source.

7. **Generated guidance and enforcement come from the same resolved provider.** The developer role, entry guide, generated AGENTS.md, requirement/defect guidance and landing checks render or consume the scenario contract; generic `dev` no longer hard-codes a path or merely says “in the form this project accepts work”. A provider cannot describe one lifecycle while its hooks accept another without `loom check` reporting it.

8. **The framework repository's `loom-dev` extension is its scenario provider.** It declares the existing Python contract: the ledger uses a stable file name plus guarantee; drafts live in `scenarios/todo/`; implementation moves them without renaming to `scenarios/`; only the active file reaches main; `scenarios/run` accepts it. Python-specific rules stay with this provider. A future Unity provider can declare a different state table and runner without changing `dev` or the engine.

9. **Only the missing seam and anchor validation are added here.** Live HMR, reversible unload, layered runtime profiles, a remote marketplace, package installation, compatibility exemptions and build-script trust are outside REQ-42. If Loom later permits executable plugins that are neither shipped by the pinned engine nor committed in the project, that distribution and trust problem becomes another requirement.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written from the confirmed design; awaiting human approval.

- capability-seams.py: modules consume a named capability independently of concrete provider and module order; inventory and check distinguish missing, active, duplicate-single-provider and cyclic graphs, refuse implicit precedence, and direct intentional multi-provider use to an explicit composite.
- module-anchors-are-validated.py: engine hooks are declared contracts; inventory shows each contribution's source and active/waiting/invalid state, refuses unknown or misspelled points, and runs a namespaced custom hook only after its owner declares it.
- scenario-provider-guides-dev.py: dev without a scenario provider explicitly permits ledger descriptions only and forbids invented artifacts; enabling a provider renders its stable reference, workspace/main lifecycle and runner consistently across generated guidance and validation, which rejects an incomplete or unsafe contract.
- loom-dev-provides-scenarios.py: loom-dev is the framework repository's active scenario provider; an approved Python draft exists only in its requirement workspace, cannot land from scenarios/todo/, moves by the same stable name without staling approval, and lands only in scenarios/ where scenarios/run accepts it.

