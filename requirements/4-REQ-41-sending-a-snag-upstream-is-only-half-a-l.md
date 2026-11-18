---
id: REQ-41
title: Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here
status: wanted
priority:
about: [snag]
owner: developer
design_by:
scenarios_by:
decided_by:
from: []
created: 2026-11-19
updated: 2026-11-19
---

# REQ-41 Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-19 如果snag就是issue，也没有我们自己的项目之间同步机制，我觉得就不要造概念，就用issue好了 (quantuzo)
- 2026-11-19 当前提issue的时候也没有搜索有没有相似issue，很容易造成issue爆炸 (quantuzo)
- 2026-11-19 实际的项目仓库还等着snag验收，如果我们不修复，或者是因为重复了，我们合并修复了，项目仓库里就会一直卡着这个验收项对吗？ (quantuzo)
- 2026-11-19 开一个需求，再开一个独立的subagent去完成设计 (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 Does the snag concept stay? It carries two things a bare issue doesn't: the Agent writes it locally with no GitHub identity or external side effect, and handing it over is a human's decision (loom.gate-human). If it goes, what replaces the human gate?
- [ ] Q-2 How is a duplicate avoided when sending? core/tools/snag.py runs gh issue create with no prior search, and the title uses the downstream-local ID ([SNAG-1]), which collides across projects. Search before creating? A different title scheme?
- [ ] Q-3 How does the upstream outcome reach the downstream ledger? Nothing syncs: the snag stays sent until a human manually marks it fixed/dropped (core's inbox says set to fixed once upstream fixes it and ./loom upgrade runs, and nothing verifies a fix actually references the ID). Auto-close on upgrade with proof? A reminder? Keep it manual?
- [ ] Q-4 How does the framework repo intake a received issue? GitHub issue #1 has no counterpart in this repo's ledger. Auto-create a local SNAG/REQ? A receive command? And should a fix be required to reference the snag ID, verified somehow?

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

