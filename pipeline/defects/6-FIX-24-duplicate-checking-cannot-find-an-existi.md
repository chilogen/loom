---
id: FIX-24
title: Duplicate checking cannot find an existing deliverable when the same problem is restated in different words
status: dropped
violates: REQ-1
at:
repro: REQ-41 is about the missing upstream/downstream snag loop. Run ./loom about 'snag upstream downstream sync' or restate that problem without already knowing its exact about tag: Loom reports no deliverable, even though the entry guide requires this command before creating a requirement to see whether the same thing exists.
owner:
caused_by:
decided_by: quantuzo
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
The duplicate-check workflow promises more than the index can do. The entry guide requires an Agent to run ./loom about before creating a deliverable to see whether "the same thing" already exists, and REQ-1's confirmed design says duplicate checking goes through Loom. But ./loom about accepts one exact about tag and compares it for string equality. It does not search titles, Wanted, Said, questions, or related tags, and it gives no ranked candidates for a natural-language restatement.

In this conversation, ./loom about "snag upstream downstream sync" returned no deliverable although REQ-41 describes exactly that loop. REQ-41 was noticed only because ./loom next happened to display its title. No duplicate was ultimately created for that first point, but the required duplicate-check mechanism failed and the next Agent cannot rely on the same accident.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
Proposed guarding scenario, awaiting human approval:

- similar-deliverable-found.py: after an existing requirement describes a problem in its title, Wanted, Said and about tags, the duplicate-check entry accepts a differently worded natural-language description of the same problem and includes that requirement among clearly ranked candidates; an unrelated requirement is not presented as a likely duplicate, and a query with no plausible match says so. The check uses only the public command that the entry guide tells an Agent to run before creating a deliverable.

## Said <!-- @said -->
- 2026-11-20 在这次交流中又暴露出一个问题：关于下游提 snag、框架开发仓库没有感知、修复后下游也没有感知的完整闭环，之前已经提过并加入了需求或 fix，但这次 Agent 不知道，说明当前索引机制有问题，无法找到相似需求。 (quantuzo)
- 2026-11-20 可能是当时 REQ-1 对去重设计考虑不足，所以当时只做了简单实现；现在发现问题后再把它引用为违反已有设计并不合理。还需要说明 Agent 是怎么找到 REQ-1 的，因为这本身也依赖索引。 (quantuzo)
