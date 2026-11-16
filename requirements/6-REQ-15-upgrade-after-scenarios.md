---
id: REQ-15
title: All scenarios must pass before changing the lock
status: dropped
priority:
about: [lock, scenario]
owner:
design_by:
scenarios_by:
from: [REQ-1]
created: 2026-11-12
updated: 2026-11-17
drop_reason: quantuzo 于 2026-11-15 决定废弃独立需求：本仓库发布新版本前已运行全场景验收，失败会拒绝发布；REQ-5 承接并行开发中检查结果与实际发布版本一致的保证，REQ-28 承接验收提速及仅对同一干净提交复用全量通过结果。REQ-15 的目标已由现有实现及 REQ-5、REQ-28 的设计承接，无需另行开发。废弃仅取消独立排期，不取消发布前全场景通过的要求，也不表示 REQ-5、REQ-28 已实现或验收完成。
decided_by: quantuzo
---

# REQ-15 All scenarios must pass before changing the lock

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 那把需求15废弃吧，记录废弃原因 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

