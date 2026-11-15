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

## Open questions <!-- @questions -->
- [x] Q-1 How does a requirement get its own worktree: an option on REQ-27's ./loom enter, or worktrees designed into enter from the start? → an option on enter: ./loom enter <ID> --worktree, added on top of REQ-27; REQ-27 stays one workspace (quantuzo)
- [x] Q-2 是否取代 Q-1 的可选 --worktree 方案：order 默认准备或复用需求工作区并返回路径，AI 使用 harness 能力在那里继续；移除整个 loom run，完成入口内部负责验收、发布锁和合入？ → 是。quantuzo 在本轮逐项同意以上交互及职责，并于最后要求推进设计与场景设计。此决定取代 Q-1 的可选 worktree 交互；它授权编写完整设计和场景候选，不代替对新文本的设计确认或场景批准。

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
本设计按 quantuzo 在 2026-11-15 的讨论重写。人已同意交互方向，并明确移除 `loom run`；本节完整文本及下面的可执行场景仍需按其实际版本分别确认、批准。需求保持 wanted，不开始产品实现。

### 一个订单对应一个代码现场，完成只发布实际验收过的组合

Loom 给一个工作项提供角色、依据、认领身份及代码现场；coding harness 承担会话、工具调用、内部 Agent 与执行。不同工作项可在各自现场同时开发，同一个工作项的执行者前后接续。账本、Git 分支和版本标签属于同一个项目，工作目录分开，项目事实共享。

原因：并行需要隔离正在编辑的文件，同时仍让所有参与者看到同一份认领、判断和进展；无需为此另建执行编排系统。

### order 先准备工作区，再返回订单

用户只需对当前 AI 说“开发这个需求”；AI 的第一步仍是 `./loom order <ID> --as <role>`。对于声明了 merge 分支的工作项，该命令默认创建或复用它的 worktree、进入它的确定分支并完成准备，然后才认领及签发订单。返回 JSON 增加绝对路径 `workspace` 和目标 `branch`，保留角色、上下文、可写范围、模型层级、token 与 issued_from 的既有含义。上下文和相对可写路径均相对于返回工作区；订单明确提示后续工具调用及 ./loom 写入、验证、完成在该目录执行。

调用者的目录、分支、暂存区和未提交文件不为另一个工作项而改变。新的工作区只从已提交的目标分支创建，不把调用者的零散文件带过去。没有已有位置时，默认路径为主工作区下面 `.worktrees/<ID>/`，由 Git 仓库及 ID 计算；不新增一个长期同步的工作目录字段。`workspace` 是本机调用结果，不是跨机器有效的固定位置。

Git 注册信息是已有位置的依据：工作项分支已在某个正常 worktree 检出时，使用并返回那个位置，包括 harness 创建的任意目录和历史上已经在调用者目录开发的现场，不再创建第二个。已有现场符合条件时直接复用；有未提交工作且必须 rebase 时拒绝并指出该现场，保留原文件。认领中的重复订单先按已有订单规则拒绝，不为一个未获准的执行者 rebase 或覆盖正在使用的现场。

原因：工作区准备属于领取工作的一部分，AI 无需提前知道 Loom 的分支或目录约定；已有工作和交接连续性比目录命名整齐更重要。

### enter 使用同一个现场，harness 负责在那里继续

`./loom enter <ID>` 默认准备或更新同一个工作区并报告绝对路径，不切换外部调用者的 checkout，不要求 `--worktree`。它不认领、不改变状态。保持 REQ-27 的 rebase、冲突后再次执行和 --abort 恢复语义，但所有操作都在该工作项现场进行；冲突提示同时说明应编辑的工作区和文件。已在正确现场、且不需要更新时，保留其中的未提交工作。

Loom 不尝试改变父进程环境或 AI 会话目录。AI 根据 workspace 使用 harness 的原生“进入已有工作区”功能，或者将后续文件路径和命令工作目录指向那里；无需新建会话，也不得把“再创建一个 worktree”当作进入已经准备好的目录。Loom 不读取会话、不安装会话迁移服务，不引入 LOOM_WORKTREE 注入平台或本需求专属的 jitr 全路径拦截。产品在可检查的发帖边界验证工作项、分支和代码位置，仍遵循 Trust first。

原因：harness 已有工作区与会话能力；Loom 返回工作所需的事实，harness 执行，二者无需互相重建。

### 准备失败不认领，公共 Git 能力没有业务调度

工作区准备使用目标工作区自己的配置、锁定引擎及已有 workspace:ready 扩展通道。hook 在目标目录运行，LOOM_ROOT 指向那里；失败应返回该路径与实际失败信息，允许修复后重试。路径被其他内容占用、分支位置不匹配、需要先处理的脏文件或 rebase 冲突，都不覆盖、删除或替换现场。

耗时准备在账本写锁外进行；检查已有订单后准备，在短账本事务内重新检查可认领性再签发，竞争失败者拿不到有效新订单。同一需求的竞争不能创建多个实际家目录；不同需求的准备和账本记录不会相互覆盖。这里只协调短暂的 Git 工作区操作，不管理执行进程，不承诺阻止脱离正常交接约定而继续写文件的旧进程。

公共的仓库工作区能力只负责按仓库、分支或版本和目标位置查找、创建、复用，以及安全移除明确可丢弃且未使用的测试工作区。它不依赖需求、订单、模型或验收场景。需求进入、现有 branching 的同类 Git 操作与 REQ-28 的共享测试世界使用这份能力，各自保留业务策略。没有声明 merge 的工作项仍按其既有实践处理，返回实际调用目录，不猜测它可以自动隔离。游戏流程是否统一属于 REQ-30，不在这里重做。

原因：共享一份 Git 操作即可避免重复建设；认领仍是业务归属，Git 注册仍是现场事实。

### 移除 run，开发入口留在 AI 对话

移除整个 `./loom run` 命令、其派工循环、执行器启动与重试、启动命令配置语义、LOOM_RUN 入口及生成文档中的使用指引。保留 `next` 的查询、角色与模型提示、order 的认领、依赖、人类判断、审查退回和正常接管能力。遗留的 [run] command 或角色 run 配置以及 LOOM_RUN 不启动任何程序。模块 hook 和模块命令的 run 字段、scenarios/run 验收入口都继续存在，不能按名字一并删除。

用户或 harness 决定何时启动多少会话；会话通过同一组 Loom 命令协作。删除先前草案中的 --jobs、自动派工、子进程回收及跨调度器执行租约，不以新后台服务替代。

本设计明确取代 design/posting.md 的 “Driving is a program” 以及 “The harness is a swappable executor”“Loom doesn't touch models”“In dsh”“Shape” 中把 Loom 定义为执行者启动器的相关表述；保留账本、订单、判断归属及 harness 独立性。在实现时同步修改这些已确认文本及角色、指南、CLI 帮助和脚手架来源，随后通过 sync 生成，不在本次设计阶段提前改它们。

原因：完整开发编排已由 coding harness 承担；Loom 保持提供可查询事实、工作入口与发帖规则的边界。

### 验收不长期占锁，结果只用于本次检查的代码

现有完成入口保持为 `./loom set <ID> status=<merge.at>`，例如需求 done 或缺陷 fixed，不增加手工加锁命令或专门合并角色。必须在工作项自己的分支和现场调用；现有判断门槛、依赖和无遗留项检查继续生效。

完成前分支必须包含当前合入目标的最新提交；即使 Git 能无冲突地自动拼接，目标有未纳入的提交也要求先 enter 更新。先确定目标提交与待验收源码，运行完整规定验收，再检查它们没有改变。验收和准备在账本锁、发布锁之外；其他工作项可以正常发帖、认领和准备。验收失败保留完整失败输出、工作区、分支和未完成状态。

一次验收期间，HEAD 改变、已跟踪输入改变或增加非忽略的未跟踪源码，均不得用于发布。测试产生的忽略输出不算源码变更。人工编辑的工作记录也不能被悄悄忽略；程序自己的验收结果仅在复核后追加并随本次提交落地，不把追加后的新提交冒充为已可复用的验收提交。这里的输入比较只服务这次完成，不建立持久指纹或跨运行验收缓存；精确干净 commit 的证据复用属于 REQ-28。

原因：检查某个版本通过，不能证明变化后的代码或两个未经组合验收的改动也通过。

### 发布锁放在完成入口内部，先复核再落地

所有本地 worktree 共享 Git common directory 中的同一个发布锁，以操作系统独占文件锁协调。锁由完成和发版命令内部获取、自动释放，不依赖 AI 自觉加锁。它只保护复核、目标分支更新、关联账本登记和版本标签等短发布阶段，不保护几分钟的验收，不持有到整个 AI 执行结束。

拿锁后重新检查目标 tip、待合入输入、订单有效性及完成条件。目标改变就拒绝，并指向 enter 与重新验收；源改变或订单被接管也拒绝。发布成功时一次 squash 提交包含实际工作及工作记录，保留 Loom-Id / Loom-Ledger / Loom-Session 指针，账本记录精确落地提交，随后登记完成。不得先让别人看到 done 再发现还没合入。清理工作项分支前安全处理它的检出现场，不删除用户未提交文件。

先拿发布锁，再进行必要的短账本事务；不得持有账本锁等待发布锁或跑验收。更新 Git 引用同时校验旧目标提交，避免过期写入。其他通过 Loom 发布的命令使用同一个入口约定；不承诺阻止绕过 Loom 的任意 Git 操作，也不把本机文件锁当成不同机器克隆之间的分布式锁。

原因：文件锁保证一次只有一个发布者，锁内版本复核保证排队之后仍在发布刚才验收的组合。

### 中断恢复不重复合入，发版遵守同一个发布边界

Git 和账本不是同一个原子存储。发布前在共享 Git 状态中留下程序可恢复的本次发布记录，关联工作项、验收依据、预期旧目标和计划落地提交；这不是新的业务状态或任务队列。Git 提交携带可追溯的账本指针，账本完成记录携带提交指针。

在 Git 已落地、最终账本登记尚未完成时中断，需求仍不显示 done。重复相同完成操作时识别已经落地的那一个提交，补齐登记，不再 squash 第二遍，不因分支已清理而失去恢复入口。若预期关系不再成立，明确拒绝并保留现场供修复，不能猜测成功。进程退出后操作系统锁自动释放，遗留锁文件本身不构成永久占用。

发版仍使用 `./loom upgrade`，先确定精确目标提交和版本选择，在锁外验收，在同一发布锁内复核目标、源码和标签选择再创建 annotated tag。目标或版本选择改变就拒绝重试，不覆盖既有标签。既有回滚到已经验收版本的语义保留，标签发布仍受同一协调。切版本不等于合入，不能顺便发布其他尚未验收的修改。

原因：短锁解决同时写入，可恢复记录解决两种持久化之间的中断，二者不能互相替代。

### 验收迁移与 REQ-28 的边界

REQ-5 依赖已完成的 REQ-27，在现有 runner 上实现和验收。REQ-28 只依赖这里小型的公共 Git 工作区能力与发布复核边界，不依赖自动派工；其 fixture 准备、独立世界、场景调度、计时和精确提交证据复用仍归 REQ-28。本轮不改变 REQ-28 的其他判断。

旧的 enter/order 场景中“调用者自动切分支、调用者脏文件随新分支带入、别处有分支就拒绝”的交互断言，提议改成“返回目标现场、调用者不动、优先复用”。原来的分支唯一性、rebase 保留提交、冲突解决/abort、判断门槛、订单来源、接管、工作记录归属与合入指针断言必须保留，不能静默删减。run-until-human 与 run-survives-rejection 提议由手动领取及审查往返场景取代；practice-swapped 和 module-answers-by-code 仅改自动派工部分，保留完整模块通用性和动态计算检查。所有改动列入场景审批，不提前修改现有已批准脚本。

本节是完整设计候选；配套 Python 场景是待批准提案，Approved 为空。人确认本节并批准场景之前，不改引擎、不删除 run、不进入 building。

### 验收退役必须作为人的判断留下记录（本轮新增待审提案）

移除产品能力可以使相应验收退役，但 Agent 不能因为脚本失败或命令被删除就自行移出全量。先在需求的 Scenarios 中列出拟退役或替换的原脚本、旧依据、原因和替代覆盖；人通过现有场景 gate 批准这份明确清单之后，才能执行归档或替换。通用的“同意开发”不授权任意删除已批准验收。

提议保留原脚本于 scenarios/archive/<REQ-ID>/，以需求为归档依据；原批准头只表示历史批准，不表示仍属于当前验收。归档目录不进入当前默认全量发现，保留旧版本复现线索。对于脚本只改交互入口而仍保留验收目标的情况，明确登记为替换并保留全部仍有效的检查；对于自动派工这类能力被取消的情况，明确登记为退役，不能用看似相似的新场景掩盖删掉了原承诺。

本轮只提交退役约定和清单的设计候选，不提前创建归档或移动旧脚本，也不另建退役状态机或后台服务。现有场景批准 gate 是本次迁移的判断入口；若以后需要通用的程序化防漏检查，再由人确定其范围。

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

### 待批准的归档及替换清单

目前没有创建 archive 或移动任何已批准脚本。以下清单是审批对象，不是已经执行的处置：

| 原脚本 | 原依据 / 变化原因 | 批准后的拟议处置及保留覆盖 |
|---|---|---|
| scenarios/run-until-human.py | design/posting.md 的 Driving is a program；人决定移除自动派工能力 | 退役自动派工承诺，原样归档到 scenarios/archive/REQ-5/；直接领取、完成及判断可见性由 run-is-retired 保留 |
| scenarios/run-survives-rejection.py | 同上；自动重派不再由 Loom 承担 | 退役自动重派承诺，原样归档；审查退回与再次领取由 run-is-retired 保留 |
| scenarios/enter-creates-branch.py | REQ-27 原进入交互被默认工作区取代 | 归档旧版本；order-workspace-lifecycle、enter-workspace-recovery 保留基础版本、命名、无认领、唯一位置和调用者保护 |
| scenarios/enter-rebases-onto-main.py | REQ-27 rebase 原则保留，执行位置改变 | 归档旧版本；enter-workspace-recovery 保留 main 更新、原提交、线性历史和脏现场拒绝 |
| scenarios/enter-conflict-loop.py | REQ-27 冲突恢复原则保留，执行位置改变 | 归档旧版本；enter-workspace-recovery 保留冲突提示、编辑后继续和 abort |
| scenarios/module-answers-by-code.py | 动态计算原则保留，末尾 run 失去适用性 | 原版本归档，用 todo 同名候选替换，其他断言保留 |
| scenarios/practice-swapped.py | 通用实践原则保留，末尾 run 失去适用性 | 原版本归档，用 todo 同名候选替换，其他断言保留 |

明确改变的交互仅为：不再切换调用者 checkout、不把调用者草稿带进新需求、不因分支在别处而拒绝复用，以及移除无人派工入口。保留的行为包括认领、来源、接管、判断门槛、工作记录、缺陷、rebase 恢复、合入指针和版本语义。

按目前 66 个正式场景计算，批准并实施上述 7 个归档/替换和 11 个候选后，正式套件为 70 个，净增 4 个，而非直接增加 20 个。其他现有场景若只在 fixture 中依赖旧的目录切换，实施时按 workspace 调整 cwd，不得删除或放宽原断言；若还要改变验收含义，另提具体候选给人批准。目录布局或“同意开发”本身不构成退役授权。

