---
id: REQ-23
title: Refining a requirement doesn't start it: claiming says who, not where
status: design
priority: high
about: [workflow, requirement, ledger]
owner: developer
design_by:
scenarios_by:
from: []
created: 2026-11-13
updated: 2026-11-13
---

# REQ-23 Complex project maintenance has one clear, predictable Loom workflow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13; narrowed on 2026-11-13 after checking the ledger: volume and traceability were already settled, only this coupling is left

Current state:
- A design can only be confirmed while the requirement is in `design`, and the only way into `design` is claiming (`claim = { from = "wanted", to = "design" }`). So refining a requirement in conversation and drafting a design for a human to confirm forces someone to claim it, and the work counts as started.

What's wanted:
- Writing a requirement's content (wanted, design, scenarios) before building neither claims it nor changes its status. A human can confirm a design and approve scenarios drafted in conversation without anyone claiming the requirement.
- Claiming only records who is doing it.

Not pursued here (already settled): how many commits the ledger gets is decided in REQ-21 (one command, one commit, folded when viewed, history never merged); mistakes are corrected by writing again, not by rolling back; the pointers between the ledger and main exist since REQ-22. When reminders appear and what gets recorded is REQ-17.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-13 我感觉一个很简单的事，现在有往非常复杂的方向演进的危险 (quantuzo)
- 2026-11-13 我说的是整个项目开发规范，不只是需求17的问题，我确实想要一个简洁的方式来维护项目，但是现在看要把整个事情做得很复杂 (quantuzo)
- 2026-11-13 但是确实日常开发情况非常复杂，你确定这几个最小原则能满足吗？但是我觉得这也不是一个无解的事 (quantuzo)
- 2026-11-13 非得要试吗？你没有足够的经验帮我设计一个方案？而且按照你说的，好像我们这个loom又要大改，但是每次大改都解决不了很丝滑的体验 (quantuzo)
- 2026-11-13 但是这么做了之后，git记录是不是也会乱 (quantuzo)
- 2026-11-13 现在这个账本和需求是怎么和main里的实现关联起来的我一直没有弄明白，压缩后commit hash变化不会导致跟踪丢失吗 (quantuzo)
- 2026-11-13 但是中间的ledger是不是就丢了，还是中间的ledger不需要记 (quantuzo)
- 2026-11-13 帮我记录一个新的需求高优 (quantuzo)
- 2026-11-13 这个需求纠结的问题是什么呢？就是ledger记太多了是吗？而且不好回滚。是不是先要回到，是不是真的记多了以及是不是需要回滚 (quantuzo)
- 2026-11-13 我记得之前有讨论过压缩ledger提交，好像说没必要，多就多 (quantuzo)
- 2026-11-13 2好像也没必要做了 (quantuzo)
- 2026-11-13 或者需求23适合跟需求17合并吗 (quantuzo)
- 2026-11-13 好的，整理一下这两个需求，马上我们要开始实现了，现在是不是先把这两个需求的设计也做了，后面在一起写ledger (quantuzo)
- 2026-11-13 req23选择方案A (quantuzo)
- 2026-11-13 合理的，补充吧，然后记账，我们将在新的会话中开始落地这两个需求 (quantuzo)
- 2026-11-13 需求23 不新增列表。只给 "Wanted, nobody on it" 加"无负责人"的筛选，删掉 "In design" 列表；在 claim-says-who.sh 里补一条断言：认领后不再出现在该列表。 (quantuzo)
- 2026-11-13 允许。进 building 只看两个门，负责人不是门。凡是能从"状态只靠门推动、认领只写负责人"推出来的，直接按这个做，不用再问。 (quantuzo)
- 2026-11-13 第 2 点：开 REQ-23 分支再开始写代码；第 1 点：删掉设计里那句 "Any further detail…"。然后帮我确认设计、批准场景 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Each verb changes only what it names: writing changes content, claiming records who, and status moves only through a gate or an explicit status change.

- Claiming no longer moves status. A requirement stays `wanted` until both gates pass, and the `design` status is removed. "Design waiting for confirmation" is computed from the Design section and `design_by`, as `./loom next human` already does. The two gates guard `wanted → building`.
- Claiming and orders work in `wanted` and `building` and set only the owner; a takeover during building works the same way.
- To-dos: no new list. "Wanted, nobody on it" shows only wanted requirements with no owner, so a claimed one leaves it; the "In design" list is removed (chosen by quantuzo, 2026-11-13).
- Entering building checks only the two gates; the owner is not a gate, so a requirement nobody has claimed may enter building (chosen by quantuzo, 2026-11-13). Any further detail that follows from "status moves only through gates, claiming writes only the owner" is decided by that principle without asking again.
- A kind's claim may leave out the status it moves to, meaning the claim only sets the owner. Practices that need claiming to move status (weave's task: claiming is starting to implement) keep it.
- Changes `design/project.md`, "The framework development practice …": the statuses become wanted, building and done; "starting is claiming" stays, and claiming no longer moves status.
- `scenarios/requirement-to-done.sh` asserts that starting enters `design`; that assertion changes with this requirement, and the human approves the change together with the other scenarios.

Why: drafting a design in conversation is refining, not starting. While `design` can only be entered by claiming, confirming a design drafted in conversation forces a claim. Whether a design waits for confirmation can be computed, and what can be computed isn't written. Considered and dropped (chosen by quantuzo, 2026-11-13): keep `design` and also let the gates pass from `wanted` — a smaller diff, but two paths into building, and `design` would still mean "claimed" rather than anything about the design.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/refine-without-claiming.sh — a requirement refined in conversation (wanted, design and scenarios written, design confirmed, scenarios approved) stays "wanted" with nobody on it; with both gates passed it enters building unclaimed, and taking it then records only who
- scenarios/todo/claim-says-who.sh — claiming a requirement only records who is on it, in "wanted" or "building": the status doesn't change, it leaves the "Wanted, nobody on it" to-do list, nobody else can claim it while the claimant is active, and a takeover after the claimant goes quiet changes only the owner
- scenarios/todo/claim-moves-when-declared.sh — a practice whose claim names a status still moves there: claiming a weave task still takes it from todo to doing
- scenarios/todo/requirement-to-done.sh — replaces scenarios/requirement-to-done.sh: wanted to done as before, except that starting records the owner and leaves the status "wanted", and the two gates take it from "wanted" to "building"

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
