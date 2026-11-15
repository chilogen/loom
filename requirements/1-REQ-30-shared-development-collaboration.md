---
id: REQ-30
title: All projects share development collaboration; game pipelines are project capabilities
status: wanted
priority: high
about: [practice, workflow, branch, order, module, acceptance]
owner:
design_by:
scenarios_by:
from: [REQ-1, REQ-27]
created: 2026-11-15
updated: 2026-11-15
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

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

