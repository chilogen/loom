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
用户希望继续通过当前 coding harness 的对话开始工作：AI 调用 order，Loom 默认准备或复用需求 worktree 并返回路径，AI 在那里继续。不同需求各自开发，同一需求复用一个现场，调用者的未提交工作不受影响。

完成时使用一把共享文件锁，把检查、全量验收、合入和登记完成串行执行；接受完成阶段排队，不再为并行验收设计发布协议。验收时账本仍可用于其他需求的进展和认领。失败保留现场交给 AI 处理，不增加自动中断恢复系统或并发发版能力。

删除 loom run 自动编排入口，保留 next、订单、人类判断、接管、审查和合入。验收变更沿用当前做法，不增加新流程；游戏协作重构及验收提速仍由其已有需求负责。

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
- 2026-11-15 我有一个问题，默认位置是主工作区的.worktrees/<ID>/，和放在 ../loom_worktree哪个更好 (quantuzo)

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
以下 4 个核心场景和 2 份旧脚本调整候选对应简化设计，均未批准。只通过 scenarios/run 执行，Approved 头为空。

- `scenarios/todo/order-workspace.py`：order 默认准备并返回工作区，调用者不动；已有现场、接管和 harness 目录复用；准备失败不认领，不同需求可以同时领取和发帖。
- `scenarios/todo/enter-workspace-recovery.py`：enter 创建或更新同一现场而不认领，保留 rebase 提交、冲突后继续、abort 和脏文件保护，不切换调用者。
- `scenarios/todo/completion-is-serial.py`：两个完成操作从验收开始排队；前者合入后，后者先更新分支再验收。排队不阻止其他需求发帖和认领；验收失败或源码变化不完成，重验后两个需求各落一个提交。
- `scenarios/todo/run-is-retired.py`：run 不再存在、启动配置不执行程序；AI 直接领取实现和审查订单，仍能退回、修复、重提、完成和查看人类判断；scenarios/run 保留。
- `scenarios/todo/module-answers-by-code.py`：既有同名场景的候选，只把末尾 run 改为 next 和直接领取，其余动态计算和模块检查断言保留。
- `scenarios/todo/practice-swapped.py`：既有同名场景的候选，只把末尾 run 改为 next 和直接领取，其余实践、角色、判断与通用性断言保留。

旧 enter 三个场景中的目录切换断言，与两个 run 场景的自动派工承诺，按本需求讨论结果需要调整；其余仍有效的检查由上述核心场景保留。其他现有场景若只需按返回工作区设置 fixture cwd，就保留原判断断言；需要改变验收含义时，继续沿用现有的讨论、授权后修改做法。不增加迁移流程或 archive 目录，当前未修改已批准脚本。

此前候选中的并行验收、锁外验收发布协议、自动合入恢复、并发发版和跨实践工作区改造不再是 REQ-5 的承诺，对应未批准草案已撤下。支持代码 req5_support 仅提供现有 runner 所需的命令、fixture 和有界子进程屏障，不是产品能力。

