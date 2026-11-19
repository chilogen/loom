---
id: FIX-24
title: Duplicate checking cannot find an existing deliverable when the same problem is restated in different words
status: open
violates: REQ-1
at:
repro: REQ-41 is about the missing upstream/downstream snag loop. Run ./loom about 'snag upstream downstream sync' or restate that problem without already knowing its exact about tag: Loom reports no deliverable, even though the entry guide requires this command before creating a requirement to see whether the same thing exists.
owner:
caused_by:
decided_by:
from: []
created: 2026-11-20
updated: 2026-11-20
---

# FIX-24 Duplicate checking cannot find an existing deliverable when the same problem is restated in different words

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixing → fixed; dropped. status=fixing is the first step of the fix; where a practice puts a gate on it, it's refused until a human judged. Claiming only records who (owner), while open or fixing.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-24), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->

## Said <!-- @said -->
- 2026-11-20 在这次交流中又暴露出一个问题：关于下游提 snag、框架开发仓库没有感知、修复后下游也没有感知的完整闭环，之前已经提过并加入了需求或 fix，但这次 Agent 不知道，说明当前索引机制有问题，无法找到相似需求。 (quantuzo)
