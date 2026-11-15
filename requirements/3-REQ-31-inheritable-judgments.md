---
id: REQ-31
title: A fresh clone, and every collaborator, sees the same ledger and versions; the author's judgments can be inherited by a derived work
status: wanted
priority: low
about: [ledger, clone, judgment]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-16
updated: 2026-11-16
---

# REQ-31 A fresh clone, and every collaborator, sees the same ledger and versions; the author's judgments can be inherited by a derived work

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-16

**Current state.** A fresh clone of the Loom repository has `main` and the version tags but no ledger (verified 2026-11-16: `git clone` fetches tags, not `refs/loom/`). In this repository `loom.toml` sets `[ledger] push = false`, and with that the engine neither pushes nor fetches: on the clone, the first `./loom` command (including `./loom setup`) silently creates an empty ledger, `./loom next` says "No to-dos", `./loom ledger sync` says "Ledger synced" while nothing was synced, and only `./loom check` shows something is off (every pointer on main is outside the ledger). The copy of the ledger on the remote is whatever was last pushed by hand.

`push = false` is deliberate, not an oversight: turning it on brings in multi-party collaboration, and how to keep that from becoming a mess is not yet thought through. That is the core of this requirement, and the fresh clone is only where it showed. When several people (or parallel implementations) work at once, their views of the state diverge. Pushing and pulling all the time would keep them aligned, but fills the repository with low-quality intermediate output. And because later work may already be built on an earlier implementation's wrong assumptions, one requirement's or defect's implementation and ledger entries cannot be reliably rolled back on their own.

**Wanted.** Everyone working on a project — a fresh clone included — sees a consistent ledger and versions, without the shared repository being flooded with unfinished output; and one requirement's or defect's implementation and record can be withdrawn reliably, with what depends on it visible.

**Direction this opens.** Open-source not just the product but the process of making it and the judgments made along the way. A second-tier user who injects little judgment of their own can take the author's published judgments and verification evidence as the base constraint, change part of the goals (e.g. trim the product), and — token cost aside — rebuild from zero into a derived work that is still reliable. This would raise what Loom is for considerably. It is an important possible direction for later iterations, but many details are unthought and present conditions cannot land it; hence low priority.

**For the record only — not a development goal.** Loom's long-term value is making creative judgment inheritable. That requires a structure able to express the relationships between judgments: an AI-native structure, not a simple data definition like JSON; possibly not at the engineering level at all but at the model level, perhaps something that displaces the Transformer, perhaps a route or paradigm toward AGI. This needs deep research far beyond what this requirement can settle. Meanwhile Loom itself is already producing a new kind of learning data.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 记录一个需求，优先级为低，在一个新的机器clone loom仓库后，只会clone main分支，不会pull ref/loom/ledger 和 tags。这证明了一个问题，如果是多人同步协作的话，状态将会不一致，最简单的办法是时刻保持push 和 pull，但是很有可能给仓库放入很多低质量的产出，这个问题在并行实现的时候也会有，引出我们没法可靠的回滚某一次需求或者bug的实现和账本，因为可能有前后依赖，之后的实现可能已经在错误的实现假设上实现。接着有了更深入的思考，设想一种开源模式，不仅是开源你的产品，而且开源作者实现的过程，过程中的判断。二级用户不需要注入太多的判断力，他在不考虑token的情况下，甚至都能通过这些作者的判断，对产品进行裁减后，直接从0开始搭建。作者的判断是一个基本的约束，一个低判断力注入的二级用户，能够借助作者公开的判断和验证依据，在改变部分目标后，得到仍然可靠的派生作品，loom整体的定位就有了重大提升。这个需求的目标很伟大，是我们之后迭代的重要可能方向，但是需要思考的细节很多，当前条件并不足以落地，所以需求优先级记为低。另外深层次的思考，loom的长期价值是让创作判断可以被继承，那么它必须拥有一种能够表达判断之间关系的结构，这个结构会是一个AI Native的结构，而不是指的一个简单的数据结构类似JSON定义，也可能不是工程层面而是底层模型层面甚至是颠覆Transformer的一种结构，甚至可能是通往AGI的一条可能的路线、范式。同样这个需要深入的研究，远不是loom这个需求能解决的，但是loom本身，也是在创造一种新的学习数据。这部分你可以记录到同一个需求中，但这个不是我们的开发目标，太大了，只是作为一个留档 (quantuzo)
- 2026-11-16 我知道是push=false的问题，核心是我没有想好打开后，引入多方协作，这个混乱的问题怎么解决，即我刚刚说的，多人协作的状态不一致，以及给仓库引入低质量实现和判断后无法回滚，所以才有那些思考 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

