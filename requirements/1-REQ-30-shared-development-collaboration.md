---
id: REQ-30
title: All projects share development collaboration; game pipelines are project capabilities
status: wanted
priority: high
about: [practice, workflow, branch, order, module, acceptance]
owner:
design_by: quantuzo
scenarios_by:
from: [REQ-1, REQ-27]
created: 2026-11-15
updated: 2026-11-16
basis_design: 7d9cf7a14bb8728f
---

# REQ-30 All projects share development collaboration; game pipelines are project capabilities

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
当前框架仓库通过 loom-dev 和通用 enter/merge 机制开发 Loom；游戏项目通过 weave 与 branching 模块使用另一套线程、任务、分支和收尾流程。两者虽然共享账本与订单，分支进入、工作区准备、合入和冲突恢复的操作体验仍不同。用户准备开始 Unity 游戏项目，希望获得与开发 Loom 一致的分支管理、账本查询和协作交接体验，并质疑游戏项目为什么需要独立的协作体系。

期望所有项目复用同一套开发协作能力：工作项及依据、订单与认领、分支和工作区、依赖与阻塞、审查、交接与接管、验证与合入、可追溯的账本和代码历史。游戏项目不应另行实现这些机制。现有 weave/branching 作为独立协作体系的定位需要重新审视，重复实现应由共享能力取代；框架开发本身也应使用这套公共能力，而不是拥有另一条专用路径。

游戏项目解决产品生产与验收问题，例如 Unity 资源导入、编译、测试、截图、性能采集、构建，以及原型调参、试玩和体验确认。项目通过共享协作机制关联工作项、执行版本、检查证据、产物和必要的人类判断。项目管线可以不同，协作保证与基本操作应一致；原型、六角色分工、线程与任务的层级、分支合入目标等不应自动成为所有游戏项目的必经流程。框架仓库的源码规范、场景验收和引擎发版约束则属于自身的项目内容。

设计需明确协作、项目流程与生产管线的边界，以及现有游戏领域能力的保留和归属；不能把删除重复协作实现等同于删除有价值的原型、试玩、素材和性能能力，也不能简单将 loom-dev 的完整流程硬编码为所有项目的流程。是否退役现有模块、如何抽取公共能力以及如何迁移，留待设计确认。

关联：REQ-1（共同引擎与实践边界）、REQ-27（分支及统一进入命令）、REQ-5（并行订单和工作区/发布协调）、REQ-26（主动交接）、REQ-4（角色与认领资格）。本需求明确公共协作与项目管线的归属，不预先改变这些需求的优先级或重复实现其能力。

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 为什么游戏开发这边单独定一套呢，我们能不能把游戏项目的这套独立的内容全部废弃，loom本身解决的是开发协作问题，游戏项目要解决的事管线问题，这两个问题是重叠还是独立的 (quantuzo)
- 2026-11-15 帮我记录一个需求 (quantuzo)
- 2026-11-16 放上游模块，game-dev 只做薄增补，不保留线程集成分支，不做迁移，游戏开发模块名用game-dev。先把这些写到账本设计中吧 (quantuzo)
- 2026-11-16 共享默认有哪些关卡可以带 (quantuzo)
- 2026-11-16 带两关，现在loom也是这两关，一起通过就好了听你的建议带前两个，加上丢 (quantuzo)
- 2026-11-16 dev，同时我确认设计，你写场景提案吧 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 共享开发模块默认带哪些人的关？ → 确认设计、批准验收两关，可一起通过；丢弃记是谁决定的 (quantuzo)
- [x] Q-2 game-dev 要不要自带玩过了这一关，还是放进试玩模块？ → 不自带；确认结果和分诊放进试玩模块，启用了才有 (quantuzo)
- [x] Q-3 共享开发模块的名字（暂名 development） → dev (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
方向由 quantuzo 于 2026-11-16 在对话中确定：共享部分放上游模块、`game-dev` 只做薄增补、不保留线程集成分支、不做迁移。共享默认带确认设计、批准验收两关，丢弃记是谁决定的。共享模块名为 `dev`，游戏增补模块名为 `game-dev`。

### 本质

协作和管线是两个独立的问题。协作回答"谁在做哪件事、依据什么、在哪做、怎么落到 main"，换项目不变。管线回答"这个产品怎么造出来、怎么知道它是好的"，换项目就变。

现在的重叠是历史造成的：`branching` 写在引擎还不管分支的时候，REQ-27 之后同一件事有了两个实现。`weave` 则把工作项的形状、流程默认值、游戏生产能力捆成了一个实践。

### 一个共享开发模块，Loom 自己也用

把可复用的部分从 `project/extensions/loom-dev` 抽成上游模块 `dev`。它声明需求（想要 → 在做 → 完成）、认领、工作记录的条目、默认的开发角色，并给 core 的缺陷加上分支与落地行为。框架仓库和游戏仓库启用的是同一个模块。引擎仍然不认识"需求"这个词。

为什么放模块而不放 core：`design/project.md` 的第一条原则不用改写，而且 core 的缺陷本来就是这个形状，即 core 声明、实践用扩展加行为。

### 任何模块都不碰分支、工作区、合入

这些只在引擎里。模块能做的是声明哪个状态合入、合到哪，以及在引擎给的时刻回答问题。

为什么：防止再长出第二套协作的是这条不变量，而不是需求住在哪个模块里。

### 线程就是需求，任务层级取消

一件事大到要并行，就拆成几个互相依赖的需求，各自落 main。合入目标只有 main，没有集成分支。

为什么：`design/weave.md` 自己说线程只有一个会话的大小，REQ-27 也定了并行只在需求之间。任务合入线程分支是 `branching` 存在的唯一理由。

### 下掉是一件新的事

拿掉已经落地的东西，就是开一个新需求，用 `supersedes` 指向它推翻的那些需求，同样要人确认，同样落成 main 上的一个提交；候选用 `./loom trace` 找。这两样由 REQ-32 提供。

为什么：做到一半发现不要，和做完了决定下掉，是同一件事，所有项目都会遇到。线程分支只解决其中最窄的一种，即一行都没进 main 之前就放弃。不确定的方向由原型挡在前面：原型留在需求自己的分支上，确认设计之前不进 main。

### 项目流程是对工作项的增补，不是另一套工作项

项目用现有的扩展通道声明三样：开工前人要判断什么、完成要什么证据、要不要分角色。

`loom-dev` 留在框架仓库的项目扩展里，只剩可执行场景的约定、`scenarios/run` 验收、引擎源码规则和发版钩子。

`game-dev` 是上游模块，因为多个游戏仓库共用。它只放游戏仓库的脚手架、`AGENTS.md` 里对游戏项目的介绍，以及"人只判断玩得出来的东西"这类指引。它不声明工作项，不带六角色和三循环，也不强带原型和试玩。

为什么：`weave` 退役后新游戏项目的脚手架没有着落，需要有东西接；但它一旦带上流程，就又成了必经之路。

### 共享默认带两关，丢弃记是谁决定的

需求从想要到在做要过两关：确认设计（要做的是不是这个、为什么这么做）和批准验收（怎样算做完）。两关各有各的依据，可以一句话同时通过；改了其中一处，只需要重新过那一关。需求被丢弃要记下是谁决定的，和缺陷一致。

验收的形式归项目。共享模块只要求有一节写明怎样算做完，并且人批准过。框架仓库规定它是 `scenarios/` 里的 Python 文件且全部通过；游戏项目可以是自动检查，加上在某个场景里玩起来应当是什么样。

完成前由人确认结果、试玩反馈的分诊，都不是共享默认。它们属于试玩能力，启用了才有：体验确认可以每个需求玩一次，也可以攒成一个构建统一试玩，选哪种是项目的判断。

为什么：开工前人要确认做什么和怎样算做完，换成游戏也成立，这也是开发 Loom 现在的体验。场景必须是 Python、必须全量通过，才是框架仓库自己的。两关分开而不合成一关，是因为合成后改任何一处都要整个重新确认。

### 管线只在四个已有接点挂上协作

工作区就绪（导入资源、装依赖）；进入某状态的条件（编译、测试、性能，证据由程序产生）；人的关（试玩、体验确认）；管线自己的交付物（构建，指向 main 上的提交）。

构建和试玩记录标明确切的源码版本，人的观察标明实际玩的是哪个版本，之后的改动不继承之前的判断。引擎不为管线加新概念，不做管线语言、调度器或产物平台。选了 Unity 不等于每个需求都多出构建、截图或试玩的步骤。

为什么：检查挂在接点上而不挂在流程步骤上，流程怎么改它都会跑。`design/weave.md` 对经线已经是这么说的。

### 删重复，不删能力

- `branching`：整个退役。工作区与准备归引擎（REQ-5），丢弃归档引擎已有，"main 只收 loom 的合入"规则进 core，发版标签随构建走。
- `weave` 的线程、任务、六角色、三循环、决策：删除。
- `weave` 的脚手架和游戏指引：进 `game-dev`。
- `weave` 的原型（目录、调参记录、禁止引用原型的规则）：独立能力模块，挂在需求的细化阶段，不是状态。
- `weave` 的构建、反馈、分诊关、`report`：与 `playtest-kit` 合成一个试玩能力，反馈的去向是需求或缺陷。
- `asset-pipeline`、`perf-budget`、`release-assets`：保留，钩子改挂到四个接点，不再依赖旧的协作实践。
- `loom-dev`：可复用部分上移到 `dev`，其余留在框架仓库。

为什么：重复的是协作，原型、试玩、素材和性能是游戏项目真正要解决的问题。

### 不做迁移

直达终态，`modules/weave/examples/` 的示例数据直接改写，旧的线程和任务 ID 不保留。

为什么：`loom-dev.from-scratch` 规定第一个游戏项目接入之前不写迁移、不留兼容，而要开始的 Unity 项目就是第一个。

### 边界

REQ-32 提供取代关联和 `trace`。REQ-5 提供工作区和串行完成，退役 `branching` 依赖它先落地。REQ-28 管验收速度，REQ-4 管角色认领资格，REQ-26 管主动交接，REQ-12 管出处（审查归它），REQ-6 管经线。本需求不重复实现它们，也不假定它们已经存在。Unity 模块只是一个使用四个接点的能力模块，另开需求。

### 检验

- 同一段脚本（开需求 → 接单 → 完成）在框架式项目和游戏项目里都跑通，两边只有启用的模块不同。
- 任何模块里都找不到分支、工作区或合入的 git 操作。
- 一个不启用原型和试玩模块的游戏项目，能把一个需求走到完成。

### 未验证

- 大功能分几个需求逐个落 main，中间状态的 main 上有半个功能。"main 上的东西都可出构建"改由检查保证，没有在真实项目上试过。
- 整套做法没有在中大型游戏项目上用过。

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
提案，尚未批准。四个新场景在需求分支 `REQ-30-shared-development-collaboration` 上：

- scenarios/todo/dev-same-in-framework-and-game.py: 新建的游戏仓库和框架仓库用同一组命令把一件事从想要走到完成，两边启用同一个 dev 模块、都过两关、都在 main 上落一个提交；游戏仓库没有线程，旧的游戏实践和分支模块不存在
- scenarios/todo/modules-leave-git-to-engine.py: 任何模块 tools/ 下的代码都不建、不切、不合、不变基分支，也不碰工作区
- scenarios/todo/game-starts-without-prototype-or-playtest.py: 新游戏仓库只带 dev 和 game-dev，没有原型、构建和试玩也能把需求走到完成；启用试玩能力后多出构建，但需求不多出步骤
- scenarios/todo/game-acceptance-is-the-projects-own.py: 游戏仓库里丢弃需求要记是哪个人决定的；怎样验收是项目自己的，项目扩展加的检查不过就不能完成，过了就能，不涉及 scenarios/run

已批准的现有场景中约一半建立在旧游戏实践的词上，本需求落地时必须改写或退役它们；改哪些、怎么改需要人另行授权，清单在批准前补到这里。

