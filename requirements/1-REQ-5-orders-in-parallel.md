---
id: REQ-5
title: Several orders running at once
status: wanted
priority: high
about: [driver, order]
owner: developer
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-15
depends_on: [REQ-27]
---

# REQ-5 Several orders running at once

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11；本轮范围由 quantuzo 在 2026-11-15 的讨论更新。

当前开发主要发生在 Claude Code、Codex 等现有 coding harness 的对话中。用户希望继续只说“开发这个需求”，AI 调用 loom order 后就能得到已经准备好的需求工作区，在那里继续设计、编写验收和实现。多个需求可以同时推进；同一个需求仍有一条分支和一个连续的代码现场，接手不另开一份。

Loom 默认创建或复用 worktree，完成必要准备后认领、返回路径；harness 负责实际工具工作目录和会话能力。调用者的分支和未提交文件不被其他需求改变。工作项共享账本、分支和版本事实，完成时在自己的工作区验收，由 Loom 协调安全合入与账本登记，防止过期验收、丢失提交、提前 done 或重试重复合入。

移除整个 loom run 自动开发编排入口及其启动配置；不再扩展为另一个 coding CLI、调度器或进程管理系统。保留 next、订单、角色、依赖、人类判断、接管、验收与合入能力；scenarios/run 验收入口和模块 hook 不受删除 run 命令影响。无需为工作区切换增加环境注入平台或专用路径拦截。

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 但是现在你搞不清需求28和需求5的关系，后面有没有可能真的需要需求5的worktree以及有可能有重复建设呢 (quantuzo)
- 2026-11-15 好的，帮我开一个独立的subagent，尽可能的给他同步需求背景，让它一起一次性做完需求28和需求5的设计 (quantuzo)
- 2026-11-15 关于第一点，我想了下可能不需要考虑这么多，因为开始需求开发，在worktree里进行落地，已经是一个通用的开发时间，之前在没有任何约束仓库中进行需求开发时，codex claude等各类coding cli都能完成创建worktree，并在worktree中开发的动作，也许我们并不需要实现，底层coding harness都已经有这个机制了，你可以深度调查一下 (quantuzo)
- 2026-11-15 loom run不是没有完整的并行开发流程，我是觉得这个是一个开发编排，有点像是在用langgraph等框架，做一个claude code等通用coding cli的工作，有点多余了，当前所有的开发流程都是在现有的claude codex等cli中执行，而且也定义了需求设计场景设计的顶层开发流程，执行的很好，整个loom run都可以直接去了，免得之后持续往里面叠加内容，使得整个项目引入不必要的复杂度 (quantuzo)
- 2026-11-15 你这个合入锁，是在哪里检查呢？我们是有一个专门合并的命令还是流程吗 (quantuzo)
- 2026-11-15 好的，那只剩worktree切换那个问题了，剩下两个我都同意，再给我解释一遍 (quantuzo)
- 2026-11-15 但是第一步，harness凭什么会创建worktreeA，正确的交互路径不是我跟harness ai说开发需求，他调用loom order，loom完成worktree初始化，loom返回信息说开发在某个worktree进行，然后harness ai执行内置的worktree切换和会话切换吗 (quantuzo)
- 2026-11-15 可以的，我们的需求终于聊明白了，推进需求设计和场景设计吧 (quantuzo)
- 2026-11-15 你的意思是有些旧验收已经不需要了？因为我们会去掉run命令？要不要创建一个archive目录，以及我们现在没有废弃某个验收的路径吧。你刚刚是在直接改场景？这好像是一个违法操作，没有经过批准（我不知道，瞎说的） (quantuzo)
- 2026-11-15 你刚刚的改动放到了哪，我都没看见你的改动提交，以及有20个场景，是不是太多了 (quantuzo)
- 2026-11-15 所以我们需要一个迁旧场景的流程吗？其实之前也出现过新的需求和FIX导致旧的场景不过的情况，但都是在实现验收过程中发现，我允许修改，然后在实现Agent中直接进行了修改，然后合并。这个问题在并行开发情况下可能会更严重，互相改验收场景就矛盾了，但是确实也存在只有在开发完成之后才能发现场景不符的情况。另外11个我感觉还是有点多，比之前的需求多多了，是整个需求太复杂了吗 (quantuzo)
- 2026-11-15 验收变更流程不需要了，我觉得现在就很好，关于需求5现在范围偏大的问题，我感觉是你想复杂了，基本上只是git 命令的组合，单独做的话一个小脚本都能搞定，你的方案里复杂度到底在哪
- 2026-11-15 简化一下需求5的方案吧 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 How does a requirement get its own worktree: an option on REQ-27's ./loom enter, or worktrees designed into enter from the start? → an option on enter: ./loom enter <ID> --worktree, added on top of REQ-27; REQ-27 stays one workspace (quantuzo)
- [x] Q-2 是否取代 Q-1 的可选 --worktree 方案：order 默认准备或复用需求工作区并返回路径，AI 使用 harness 能力在那里继续；移除整个 loom run，完成入口内部负责验收、发布锁和合入？ → 是。quantuzo 在本轮逐项同意以上交互及职责，并于最后要求推进设计与场景设计。此决定取代 Q-1 的可选 worktree 交互；它授权编写完整设计和场景候选，不代替对新文本的设计确认或场景批准。

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
本节是按 quantuzo 本轮要求简化后的完整设计候选，尚待确认；场景候选也尚待批准。只设计，不进入 building。

### 各自开发，排队完成

每个订单得到一个确定的代码现场；不同工作项在自己的 worktree 中开发、共享同一账本。Loom 提供订单、工作目录、判断和合入入口，现有 coding harness 负责会话与执行。申请完成时排队验收和合入。

原因：目录隔离解决同时开发，串行完成解决同时写入主分支，用既有 Git 与账本能力即可。

### order 默认准备并返回现场

用户对 AI 说“开发这个需求”，AI 直接调用 `./loom order <ID> --as <role>`。对已经声明 merge 分支的工作项，Loom 查找该分支已有的 worktree；没有就从目标分支的已提交版本创建，默认位置是主工作区的 `.worktrees/<ID>/`。已有位置直接复用，包括 harness 创建的目录和历史上已经在原目录开发的现场。定位以 Git 注册信息为准，不另设目录数据库。

在目标目录按其 lock 和配置完成准备，沿用 workspace:ready hook；准备失败、路径被占或需要先处理脏工作时，保留现场、指出路径，不认领。检查已有认领，准备完成后按既有订单规则签发；竞争同一工作项时只允许一个有效新订单。返回原订单字段，并增加绝对路径 workspace 和 branch。没有 merge 声明的类型保持既有工作方式，返回实际目录。

调用者的 checkout、暂存及未提交文件不被另一个工作项移动或复制。AI 根据返回路径使用 harness 的进入已有目录能力，或将工具 cwd/文件路径指向那里；后续 Loom 命令也从该目录执行。Loom 不替换 AI 会话，不给父进程注入环境，不新增路径拦截。

原因：准备现场是领取工作的一部分；AI 只需领取，再到返回位置工作。

### enter 更新同一个现场

`./loom enter <ID>` 使用同一套查找或创建动作，报告路径，不认领、不改变调用者 checkout。更新仍用 REQ-27 的 rebase：有冲突就提示工作区和文件，AI 编辑后重跑 enter；--abort 恢复该现场的分支。已有未提交工作不被覆盖；不需要 rebase 时可以原样继续，需要 rebase 时先拒绝并说明。

原因：继续使用已有的 Git 更新和恢复流程，不另做工作区生命周期系统。

### 完成命令持锁跑完验收和合入

入口仍是 `./loom set <ID> status=<merge.at>`，例如 done 或 fixed。所有本地 worktree 使用 Git common directory 中同一把操作系统文件锁。命令先取锁，再检查自己的现场、分支、已有判断和依赖；分支未包含最新目标提交就提示先 enter，不自动把未验收的组合合入。

持锁运行完整规定验收。通过后确认源代码没有变化、订单与完成条件仍有效，再 squash 合入，保留现有工作记录和 Git/账本指针，成功后登记完成。验收失败就返回完整失败信息，保留未完成状态和工作。锁覆盖整个检查、验收、合入及完成登记；其他完成操作等待，取锁后再检查自己的分支是否已经落后。

这把合入锁不同于账本写锁：长验收期间不持有账本写锁，其他工作仍可记录进展和领取订单；账本只在实际复核、登记时短暂加锁。顺序为先合入锁、后短账本事务，不反过来等待。正常退出、失败或进程终止由操作系统释放文件锁。

发生中断或 Git/账本操作失败时明确报错、保留已有文件和提交；由 AI 查看实际状态并按现有方式处理。本需求不增加持久事务记录、自动续传或任意中间状态的自动恢复承诺。

原因：接受完成阶段排队，就无需把验收拆成锁外计算、锁内发布的协议；安全边界容易解释和验证。

### 移除 run，其他边界保持简单

删除整个 loom run 自动派工入口、启动配置语义和 LOOM_RUN，以及帮助、脚手架和设计中对应的启动器表述；保留 next、order、角色和模型提示、判断、接管、审查退回及直接命令协作。模块 hook/命令的 run 字段与 scenarios/run 是不同用途，继续保留。移除时修订 design/posting.md 中 Driving is a program 等已被本次人类决定取代的段落，并从源文件 sync 生成适配内容。

本需求只组合 order、enter、完成入口需要的 Git 动作，可共享少量函数；不建立可配置工作区框架，不统一改造游戏 branching，不增加调度器、执行租约、自动中断恢复或并发发版。upgrade 继续现有流程，在开发合入结束后发版。

REQ-27 是已有分支基础。REQ-28 继续负责验收提速、fixtures、计时与精确提交结果复用；它可以复用这里实际已有的 Git 小函数，不要求 REQ-5 先建设跨实践工作区抽象。本轮顺序仍是先 REQ-5，后 REQ-28。

验收调整沿用当前做法：开发中发现需要改旧场景时，说明具体原因、获得人的授权后修改合入。不增加验收变更流程或 archive 目录。当前只提交下面的候选，尚未更改任何已批准脚本。

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
以下为完整设计的可执行验收提案，尚未批准。按 quantuzo 对场景数量的反馈，把原来过细的 20 个草案整理为 9 类核心验收和 2 份既有脚本替换候选，共 11 个场景文件。相关条件在同一场景中检查，不删减有效覆盖。全部使用 Python 标准库、导入 scenarios/lib.py，并只通过 scenarios/run 执行；Approved 头保持为空。

### 九类核心验收

- `scenarios/todo/order-workspace-lifecycle.py`：order 默认准备并返回唯一现场，保留调用者分支和未提交内容，工作记录落在返回目录；enter、重复领取、正常接管和 harness 已有位置遵循复用规则，旧 token 被拒绝。
- `scenarios/todo/workspace-preparation-contract.py`：路径被占用或 workspace:ready 失败都不认领、不覆盖，修复后能在正确 cwd、LOOM_ROOT 和 lock 下准备；任意实践的 merge 声明获得同一合同，未声明 merge 的类型不被强制隔离。
- `scenarios/todo/enter-workspace-recovery.py`：直接 enter 准备但不认领，clean rebase 保留提交和线性历史；冲突指出目标现场，编辑后重跑可继续，abort 恢复该分支，脏现场拒绝时保留文件，调用者始终不动。
- `scenarios/todo/parallel-orders-share-ledger.py`：不同需求能同时领取和发帖，代码隔离、账本更新全部保留；同一需求的竞争只有一个有效新订单和一个实际现场。
- `scenarios/todo/completion-validates-current-inputs.py`：完成前和发布前都检查工作区、判断、订单与验收依据；失败验收、落后 main、验收期间新增源码、修改文件或移动 HEAD、接管或批准依据变化，都不能发布旧结果；更新、重验或重新确认后才能完成。
- `scenarios/todo/concurrent-completion-keeps-facts.py`：长验收不阻塞其他需求发帖和认领；同行先落地或两个需求同时完成时，过期结果必须拒绝，更新重验后各落一个提交，代码和账本事实不丢。
- `scenarios/todo/completion-recovers-landed-commit.py`：通过外部 Git 测试包装器在实际落地后中断发布，账本仍未 done；重试登记同一个提交，不重复 squash，也不遗留永久占锁。
- `scenarios/todo/release-rechecks-target-and-tag.py`：发版验收期间同行合入令旧结果失效；两个发布者不能覆盖同一版本，成功 annotated tag 指向精确提交，既有回滚语义保留。
- `scenarios/todo/run-is-retired.py`：CLI 不再提供 run，遗留启动配置和 LOOM_RUN 不启动程序；通过 AI 直接领取实现和审查订单仍能处理退回、修复、重提和完成，next human 仍提供有依据与选项的判断卡，scenarios/run 继续存在。

### 两份既有脚本替换候选

- `scenarios/todo/module-answers-by-code.py`：完整保留同名旧场景的动态待办、创建/完成条件、上下文和模块检查断言，仅将末尾 run 改为 next 查询和直接领取订单。
- `scenarios/todo/practice-swapped.py`：完整保留同名旧场景的核心独立性、替换实践、角色、状态、依赖、判断、历史和无游戏词汇断言，仅将 PIECE-3 自动派工改为 next 查询和直接领取。

支持代码 scenarios/todo/req5_support/ 只负责一次性 fixture、外部命令和有界进程等待，不是产品实现。并发通过项目 verify 命令和外部 Git 建立可观察屏障，不 monkey-patch Loom 内部函数、不增加产品故障注入开关。相关条件合并到同一个场景时，为避免一个失败污染后续检查，使用相互独立的临时测试世界。真实 harness 会话迁移没有被这些 CLI 场景伪装为已验收能力；这里验证返回可用路径后从该处执行的合同。

### 受本需求影响的旧场景

沿用现有验收变更做法：在开发中发现需要修改的场景，说明具体改动，获得人的授权后修改并合入。不新增迁移流程或 archive 目录。以下仅列出当前已知的影响范围，尚未修改旧脚本。

| 原脚本 | 原依据 / 变化原因 | 变化原因及保留覆盖 |
|---|---|---|
| scenarios/run-until-human.py | design/posting.md 的 Driving is a program；人决定移除自动派工能力 | 退役自动派工承诺，移除对应旧场景；直接领取、完成及判断可见性由 run-is-retired 保留 |
| scenarios/run-survives-rejection.py | 同上；自动重派不再由 Loom 承担 | 退役自动重派承诺，移除对应旧场景；审查退回与再次领取由 run-is-retired 保留 |
| scenarios/enter-creates-branch.py | REQ-27 原进入交互被默认工作区取代 | 调整相应旧场景；order-workspace-lifecycle、enter-workspace-recovery 保留基础版本、命名、无认领、唯一位置和调用者保护 |
| scenarios/enter-rebases-onto-main.py | REQ-27 rebase 原则保留，执行位置改变 | 调整相应旧场景；enter-workspace-recovery 保留 main 更新、原提交、线性历史和脏现场拒绝 |
| scenarios/enter-conflict-loop.py | REQ-27 冲突恢复原则保留，执行位置改变 | 调整相应旧场景；enter-workspace-recovery 保留冲突提示、编辑后继续和 abort |
| scenarios/module-answers-by-code.py | 动态计算原则保留，末尾 run 失去适用性 | 用 todo 同名候选调整原场景，其他断言保留 |
| scenarios/practice-swapped.py | 通用实践原则保留，末尾 run 失去适用性 | 用 todo 同名候选调整原场景，其他断言保留 |

明确改变的交互仅为：不再切换调用者 checkout、不把调用者草稿带进新需求、不因分支在别处而拒绝复用，以及移除无人派工入口。保留的行为包括认领、来源、接管、判断门槛、工作记录、缺陷、rebase 恢复、合入指针和版本语义。

按目前 66 个正式场景计算，批准并实施上述 7 个旧场景的移除/替换和 11 个候选后，正式套件为 70 个，净增 4 个，而非直接增加 20 个。其他现有场景若只在 fixture 中依赖旧的目录切换，实施时按 workspace 调整 cwd，不得删除或放宽原断言；若还要改变验收含义，另提具体候选给人批准。不新增验收变更或退役机制。

