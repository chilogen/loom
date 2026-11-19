---
id: REQ-45
title: An occupied order identifies its holder and lets the initiating user authorize an early takeover
status: wanted
priority:
about: [order, claim, session, takeover, handover]
owner: developer
design_by:
scenarios_by:
decided_by:
from: [REQ-11, REQ-26]
created: 2026-11-20
updated: 2026-11-20
---

# REQ-45 An occupied order identifies its holder and lets the initiating user authorize an early takeover

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-20

Current state: an order records an initial harness/session locator from REQ-11, but when another Agent encounters the occupied order it is not told enough to find and contact the active holder or the user who initiated the work. Takeover is refused until the fixed stale timeout, even when that user knows the holder has gone dormant. REQ-26 covers a cooperative handover by the current holder, not this unavailable-holder case.

Wanted: while an order occupies a task, Loom exposes the holder’s available working identity and location — including AI session, coding harness, and the identity of the user who initiated the task — without treating unavailable metadata as known. A would-be successor can use that information to contact the holder instead of working around Loom. If the holder is dormant and cannot hand over, the initiating user can explicitly confirm an early forced takeover; Loom invalidates the old token and records who authorized the takeover, rather than requiring the successor to wait for the generic stale timeout or bypass it.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 有一个对象锁定某个任务时，要记录他的信息，比如ai session，coding harness，发起任务的用户身份，当出现我们这种想接受但是不能跳过loom的时候，能够知道这个占用对象在哪里工作，从而去交流，如果他已经休眠，也可以回复用户，让用户确认，强制接管 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

