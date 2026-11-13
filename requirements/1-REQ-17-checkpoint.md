---
id: REQ-17
title: checkpoint doesn't write empty commits to the ledger; it only reminds when something may have been missed
status: wanted
priority: high
about: [session, ledger, rule]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-13
---

# REQ-17 Remove the checkpoint wrap-up mechanism

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12; direction changed on 2026-11-13: don't delete checkpoint, remove its side effects

Current state:
- Every run of `./loom checkpoint` writes an empty `checkpoint` commit to the ledger, used as the boundary of "where this session starts". Rule `loom.checkpoint` reminds at the end of every turn in Loom projects, Agents comply, and the ledger gets one empty commit per turn.
- This reminder shows up every turn and should be ignored most of the time (its text even says "ignore this if there's nothing"), so Agents learn to ignore it, and skip it too on the turn where a human's decision really was missed.

What's wanted:
- Decisions humans make in conversation must be written back into deliverables, and that stays; `./loom checkpoint` still lists the deliverables this session wrote and where each kind of decision is written back.
- `./loom checkpoint` is read-only and writes nothing to the ledger. "This session" is computed from the `Loom-Session` already on ledger commits, not from boundary markers.
- The wrap-up reminder appears only when there are signs something may have been missed; with no signs, it doesn't appear. The exact conditions are set in the design.
- Nothing is written without a named target: the human's words go to the deliverable the turn is about, all of one turn's words in one command (`add <ID> said text=… text=…`). A turn that names no deliverable records nothing, and no deliverable is created just to hold words; a new one only when the human asks for it.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 先合并一下之前的commit，删掉checkpoint这个也集成一个需求，优先级中 (quantuzo)
- 2026-11-12 我的意思就是 commit fixup和rebase --autosquash一起执行 (quantuzo)
- 2026-11-12 另外这个属于需求讨论中的点，合并到远端并且已经进入了实现的需求当然不能随便改动了，到时候得重建需求和实现 (quantuzo)
- 2026-11-12 那你fixup提交到checkpoint需求里吧 (quantuzo)
- 2026-11-13 这好像是两件事，你帮我重新理解一下，当时删除这个是因为没动一下ai都会忘ledger里提交一个空的commit，或者可能当时需求理解错了 (quantuzo)
- 2026-11-13 可以的，然后需求提升为高，而且你刚刚创建的那个多余checkpoint提交删除吧 (quantuzo)
- 2026-11-13 可以的，这两个小问题都在req17里修复，你现在先手动改一下，使它符合标准 (quantuzo)
- 2026-11-13 为什么不支持一个命令可以写好几条呢？但是怎么做的话是不是触发时机就不确定了，怎么知道什么时候可以写呢？而且现在是怎么做的，用户一发消息，就会调用loom往ledger里面写吗，如果是这样会有问题吧，可能都不是想在这个仓库协作，或者聊某个具体的需求 (quantuzo)
- 2026-11-13 所以我们刚刚聊这么多，是不是写了好多checkpoint提交 (quantuzo)
- 2026-11-13 好的，整理一下这两个需求，马上我们要开始实现了，现在是不是先把这两个需求的设计也做了，后面在一起写ledger (quantuzo)
- 2026-11-13 req17这个判断AI 这轮最后的回复里提到了账本里真实存在的编号你打算怎么做，包括没有明确的目标就不写 (quantuzo)
- 2026-11-13 合理的，补充吧，然后记账，我们将在新的会话中开始落地这两个需求 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
