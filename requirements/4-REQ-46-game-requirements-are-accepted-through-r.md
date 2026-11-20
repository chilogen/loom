---
id: REQ-46
title: Game requirements are accepted through real play, not scripts alone
status: wanted
priority:
about: [game, acceptance, playtest, scenario, build, input, visual]
owner: developer
design_by: quantuzo
scenarios_by:
decided_by:
from: [REQ-42]
created: 2026-11-20
updated: 2026-11-21
basis_design: 7773b63414c24556
---

# REQ-46 Game requirements are accepted through real play, not scripts alone

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Current state: `dev` runs a project's program acceptance and lands a passing requirement directly on main. `game-dev` adds no runtime acceptance. `playtest-kit` records human play only for a build whose commit is already on main. A game feature can therefore land even when scripts pass but a player cannot use the scene, controls, rendered result or recovery path.

Wanted: an optional Unity capability makes real play a pre-merge acceptance condition. When the plugin is enabled, an independent Agent follows human-approved play guides against the exact candidate, continuously operates the game through player-visible controls, records what it did and saw, and contributes an explicitly sourced judgment; a current pass is required before the requirement can land. Enabling the plugin activates this whole flow without further project configuration. Without it, the flow does not exist, and neither `dev` nor `game-dev` assumes Unity.

The playable run complements normal program scenarios and post-merge human playtesting. It prepares and launches the candidate once, carries state forward as real play does, reaches required states through product behavior rather than test-only backdoors, and repeats only when the candidate changes or the approved guide itself requires a process boundary.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 当前的游戏开发验收，只能通过脚本验收，这是不合理的，而是应该实现真实的游玩验收。 (quantuzo)
- 2026-11-20 这是另一个Agent给的方案，你可以看看，你也允许自己去探索别的方法。 (quantuzo)
- 2026-11-20 我觉得这个应该是一个插件，而不应该成为默认的，因为之后可能不是unity开发。 (quantuzo)
- 2026-11-20 无论是程序验收，截图录像，真实游玩，是不是每一个验收都得重新初始化环境，这样的话性能会及其的低。 (quantuzo)
- 2026-11-20 真实的游玩过程本来就是连续的，如果因为状态问题导致验收失败，那肯定是存在实现问题或者是 bug。需要小车在某个位置时，要么游戏有一键重置功能，要么 AI 利用游戏的 play 功能把小车移动到指定位置。 (quantuzo)
- 2026-11-20 这个验收场景确实要和常规的验收不一样，类似一个游玩指南，然后 AI 根据这个游玩指南去进行游玩，本身也承担着一定的判断过程。 (quantuzo)
- 2026-11-20 这个验收应该有一个独立的 Agent，区别于开发 Agent 去进行验收，以避免上下文过长。 (quantuzo)
- 2026-11-20 注入 unity-playable-acceptance 插件后就应该默认改变验收合并流程；这个流程与实际游玩验收绑定，没有插件时自然没有必要存在，不应该还要求项目单独写一个流程。 (quantuzo)
- 2026-11-20 启用插件就应该自动改变合并流程；这一点不应该需要人再次提醒。如果现有结构不能自然表达，就应检查模型判断或仓库的插件结构。 (quantuzo)
- 2026-11-20 playable acceptance 和 playtest-kit 看起来有冲突，需要明确两者的区别以及是否应该分开。 (quantuzo)
- 2026-11-20 按符合性验收与探索性 playtest 的区别处理，整体设计确认，继续推进。 (quantuzo)
- 2026-11-21 需要确认这些场景在当前项目中是否存在真正的验收条件，而不只是描述流程。 (quantuzo)
- 2026-11-21 如果没有进一步追问，场景中的“一次构建和启动、连续游玩、只能通过玩家路径到达状态”究竟准备如何被实际验证？ (quantuzo)
- 2026-11-21 这些场景都是错误的，边界没有守好；Loom 是开发协作项目，不应该为了自身验收初始化 Unity 项目。 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 “真实游玩验收”的最低保证是什么：所有玩家可见需求都必须启动构建后的 Player，还是允许真实场景中的 Play Mode 输入验收，并只在构建/系统边界相关时要求 Player？建议：按场景声明证据层级；玩家可见需求至少通过真实场景与公开输入路径，涉及打包、渲染后端、分辨率或窗口行为时必须运行构建后的 Player。 → Withdrawn as a separate choice. The consolidated design defines a built development Player as the Unity provider default, permits Editor Play only when the approved guide explicitly accepts that boundary, and requires the relevant built/OS surface for packaging, rendering or window behavior.
- [x] Q-2 自动运行证据和人类体验判断如何分工？建议：可机械判断的连接、运动、复位、启动和窗口行为由程序验证；视觉可读性、手感和“像不像”由人对绑定精确版本的截图/录屏或可玩构建作判断，程序不能代签。 → Withdrawn as a separate choice. The consolidated design makes each approved guide name program, Agent or human-only judgment and records provenance; the independent play acceptor performs Agent-judged observations, while deliberately human-only questions remain human gates.
- [x] Q-3 先做 Unity 专用 scenario provider，还是先抽象通用的 real-play provider？建议：先实现 Unity provider，并只复用 REQ-42 已有的 scenario capability seam；等第二个引擎出现后再提炼跨引擎合同。 → 做成显式选择、非默认启用的引擎专用验收插件；Loom 只保留稳定的场景/证据接缝，game-dev 不假定 Unity。先实现 Unity 插件不代表把 Unity 写进默认流程，未来 Godot、Unreal 或其他引擎由各自插件提供实现。 (quantuzo)
- [x] Q-4 外部对象级驱动采用哪种依赖策略？建议：不把 AltTester、Poco 或 GameDriver 写成强制依赖；provider 定义可配置 driver，并提供一个许可宽松、可在 CI 运行的默认路径，商业/GPL 驱动作为项目选择。 → Withdrawn from product design. Driver selection is an implementation detail owned by the Unity provider; its contract is player actions and observations, and AltTester, Airtest/Poco, GameDriver or computer use remain replaceable subject to licensing and support.
- [x] Q-5 验收隔离应以什么粒度重新初始化？建议区分“逻辑干净”与“物理全新”：一次提交的验收运行复用依赖导入、构建产物和兼容的 Player 会话；每个场景声明最低隔离级别（状态复位、场景重载、进程重启、完整冷环境），runner 按兼容 fixture 分组执行。缓存必须由提交、引擎版本、平台、依赖和配置指纹约束，不能让前一场景的游戏状态或旧提交证据泄漏到后一场景。 → 真实游玩验收以连续游玩旅程为单位，不要求每个场景重新初始化或获得人工隔离状态。后续检查可以承接此前真实操作产生的状态；需要特定起点时，Agent 必须通过玩家可用的公开路径到达，例如新开局、一键重置或实际操控对象移动。无法通过产品能力恢复或到达需求规定的状态，应作为实现问题或缺陷暴露，不能用测试专用后门掩盖。仅当验收对象本身是首次启动、安装或进程边界时才要求相应重启或冷环境。 (quantuzo)
- [x] Q-6 真实游玩验收位于落地前还是落地后？当前 dev 是程序 verify 通过即落 main，playtest-kit 只玩已经在 main 的 build。建议：启用该插件后，独立验收 Agent 必须在 requirement 候选提交上通过游玩验收，结果成为进入 done/合并 main 的硬条件；落地后的 playtest-kit 继续承担更广泛的人类反馈和发布判断。 → 真实游玩验收是启用该插件后自动注入的合并前硬门槛：插件启用时，适用的 requirement 必须由独立验收 Agent 按游玩指南通过后才能进入 done 并合并 main；插件未启用时，这个回路、角色和条件均不存在，项目无需另写或重复选择流程。 (quantuzo)
- [x] Q-7 谁执行真实游玩验收？建议：由独立于 developer 的验收角色领取单独 order/session，读取 requirement、获批的游玩指南和候选构建；它可以操作、观察、判断并发布证据，但不能修改产品代码。失败交回开发回路，修复后由新的验收运行复查。 → 由独立于开发 Agent 的验收 Agent 执行，以控制上下文长度并避免开发者自证；验收 Agent 按独立会话/order工作，负责游玩、观察、判断和记录，不承担实现修改。 (quantuzo)
- [x] Q-8 真实游玩场景采用什么形式？建议：它不是调用断言函数的普通脚本，而是人批准的游玩指南，描述目标、玩家可用的操作、要观察的现象和判断问题；验收 Agent 自主选择具体操作路径并连续游玩，提交输入轨迹、截图/录像、观察和带来源的判断。 → 采用区别于常规程序场景的游玩指南；独立验收 Agent 根据指南自主进行真实游玩，并承担指南所要求的观察与一定判断过程，同时记录其操作、证据和判断来源。 (quantuzo)
- [x] Q-9 合并前的 playable acceptance 与 playtest-kit 应是什么关系？建议：保留两个不同语义的回路，但共享引擎启动、输入、截图、录像等底层能力。Playable acceptance 是对获批 requirement 的符合性判断，绑定未合并候选并产生 pass/fail；playtest-kit 是对 main build 的开放式人类体验研究，产生 observation/feedback/triage 和发布判断。前者不能把新想法当失败，后者不能把符合原需求当成体验已经足够好。 → 保留两个不同语义的回路并共享底层游玩设施：playable acceptance 对未合并候选作 requirement 符合性 pass/fail 并阻止落地；playtest-kit 对 main build 做开放式真人体验研究，产生 feedback、triage 和发布判断。两者不共享 verdict 或 lifecycle。 (quantuzo)
- [x] Q-10 真实 Unity 端到端验收如何进入本框架仓库的完成条件？当前 scenarios/run 能稳定检查 Loom 工作流，但不启动 Unity Player。建议保留快速的确定性流程场景，并增加一个模块拥有的真实 Unity fixture：构建 development Player、通过玩家输入完成短旅程、保存截图/录像并验证证据；只有修改 unity-playable-acceptance 或它依赖的共享接缝时才要求该昂贵场景，缺少所需 Unity 环境时明确失败而非跳过。当前 runner 尚无按变更路径选择昂贵场景的一等能力，设计需要决定是本需求一并补上，还是让全套 scenarios/run 每次都运行 Unity。 → Loom 框架仓库的验收不得初始化或运行 Unity。这里最多验收引擎无关的插件扩展与合并条件；真实 Unity 项目、Player、输入和视觉端到端验收属于 unity-playable-acceptance 插件自身或采用它的 Unity 项目。原六个场景撤回。 (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Confirmed by quantuzo after the exploratory discussion was consolidated and the relationship to playtest-kit was clarified.

The design is `design/playable-acceptance.md` in full, specifically:

- **Activation is the workflow switch** — enabling the optional Unity module activates its complete flow; no second project choice exists, and `game-dev` remains engine-neutral.
- **Program checks and playable acceptance are different evidence** — normal executable scenarios remain, while human-approved play guides describe journeys for an Agent rather than scripts that call product internals.
- **The module injects one pre-merge loop** — a clean candidate is submitted, an independent play-acceptor order judges it, and only a pass for the exact current commit permits `done` and landing.
- **Playing is one continuous journey** — prepare/build/launch once, carry real game state forward, and reach prerequisites only through player-visible behavior; inability to recover is a product failure.
- **Judgment has explicit provenance** — program facts, Agent judgments and deliberately human-only judgments are distinct and never impersonate one another.
- **Unity supplies the play surface, not Loom** — the provider owns replaceable tools and defaults to a built development Player; passing evidence cannot depend on gameplay-method calls or state injection.
- **Conformance acceptance is not exploratory playtesting** — the pre-merge Agent run produces pass/fail against an approved requirement, while post-merge human playtesting produces feedback and release triage; they may share lower-level play facilities but no verdict or lifecycle.
- **Boundaries** — this optional pre-merge capability neither replaces program acceptance nor post-merge human playtesting and adds nothing when disabled.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project's resolved scenario contract accepts: one per line, each by its stable reference, with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written from the confirmed design; awaiting human approval.

- playable-plugin-injects-merge-gate.py: without the plugin dev lands normally; enabling it automatically injects the play-guide contract, independent acceptance queue and exact-candidate pass as a pre-merge condition, with no second workflow setting.
- play-acceptor-judges-exact-candidate.py: a separate play-acceptor judges the pinned candidate without editing product code; failure returns observations, success belongs only to that commit, and a later change requires a new run.
- play-guide-is-one-continuous-journey.py: one run prepares, builds and launches once, carries game state through the guide, reaches prerequisites through player-visible actions and treats an unavailable recovery path as product failure.
- play-verdict-keeps-its-provenance.py: program facts, Agent judgments and human-only judgments remain distinguishable; the Agent can settle its own questions but cannot impersonate the human.
- unity-play-surface-is-player-facing.py: the Unity provider defaults to a built development Player, uses Editor Play only when the approved guide permits it, and never accepts gameplay-method calls or component writes as player evidence.
- playable-acceptance-is-not-playtest.py: pre-merge Agent conformance can permit landing but cannot satisfy post-main human playtesting; playtest feedback creates future work and affects release without rewriting the earlier conformance verdict.

