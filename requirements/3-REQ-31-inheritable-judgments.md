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

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 记录一个需求，优先级为低，在一个新的机器clone loom仓库后，只会clone main分支，不会pull ref/loom/ledger 和 tags。这证明了一个问题，如果是多人同步协作的话，状态将会不一致，最简单的办法是时刻保持push 和 pull，但是很有可能给仓库放入很多低质量的产出，这个问题在并行实现的时候也会有，引出我们没法可靠的回滚某一次需求或者bug的实现和账本，因为可能有前后依赖，之后的实现可能已经在错误的实现假设上实现。接着有了更深入的思考，设想一种开源模式，不仅是开源你的产品，而且开源作者实现的过程，过程中的判断。二级用户不需要注入太多的判断力，他在不考虑token的情况下，甚至都能通过这些作者的判断，对产品进行裁减后，直接从0开始搭建。作者的判断是一个基本的约束，一个低判断力注入的二级用户，能够借助作者公开的判断和验证依据，在改变部分目标后，得到仍然可靠的派生作品，loom整体的定位就有了重大提升。这个需求的目标很伟大，是我们之后迭代的重要可能方向，但是需要思考的细节很多，当前条件并不足以落地，所以需求优先级记为低。另外深层次的思考，loom的长期价值是让创作判断可以被继承，那么它必须拥有一种能够表达判断之间关系的结构，这个结构会是一个AI Native的结构，而不是指的一个简单的数据结构类似JSON定义，也可能不是工程层面而是底层模型层面甚至是颠覆Transformer的一种结构，甚至可能是通往AGI的一条可能的路线、范式。同样这个需要深入的研究，远不是loom这个需求能解决的，但是loom本身，也是在创造一种新的学习数据。这部分你可以记录到同一个需求中，但这个不是我们的开发目标，太大了，只是作为一个留档 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

