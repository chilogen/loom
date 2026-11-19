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

Current state: an order records an initial harness/session locator from REQ-11, but when another Agent encounters the occupied order it is not shown a reliable current-holder record. In the REQ-43 incident, the would-be successor had to reconstruct clues manually: the order row in `./loom history` supplied the harness and issuing session, `git worktree list` supplied a local workspace, and Git history supplied recent branch activity. That reconstruction can be mistaken for the current holder even though REQ-11 deliberately defines `issued_from` only as the session that issued the order, not proof of which session is executing it now. It also gives no way to tell whether that session is alive, contact or wake it, locate work on another machine, identify who may authorize an override, or act on that authorization.

Takeover is refused until the fixed stale timeout, even when the user who initiated the task knows the holder has gone dormant. REQ-26 covers a cooperative handover by the current holder, not this unavailable-holder case.

Wanted: while an order occupies a task, Loom exposes a structured, explicitly qualified occupancy record: the order’s issuing source, the most recent actual activity source, available AI session and coding-harness locators, work location when known, initiating user, and last activity time. Unknown or historical clues must not be presented as a verified current holder. A would-be successor can use the available locator to contact the holder instead of reconstructing clues or working around Loom.

If the holder is dormant and cannot hand over, the initiating user can explicitly confirm an early forced takeover. Loom invalidates the old token immediately and records who authorized the takeover, rather than requiring the successor to wait for the generic stale timeout or bypass it.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 有一个对象锁定某个任务时，要记录他的信息，比如ai session，coding harness，发起任务的用户身份，当出现我们这种想接受但是不能跳过loom的时候，能够知道这个占用对象在哪里工作，从而去交流，如果他已经休眠，也可以回复用户，让用户确认，强制接管 (quantuzo)
- 2026-11-20 你是怎么拿到的，这样的话我们的需求45是不是没有必要了 (quantuzo)
- 2026-11-20 你把这次发现也写道需求45中吧 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft for human confirmation. This extends REQ-11's order-source snapshot and complements REQ-26's cooperative handover; it does not change either requirement's meaning.

### An occupied order identifies the place that took it

Treat the active order, not the generic role name or the latest deliverable write, as the holder. Its public holder description contains the role, the immutable `issued_from` harness/session snapshot established by REQ-11, the available initiating-user identity, and the current idle duration. `./loom show <ID>` includes this active-order description, and a refused `./loom order` reports the same description before explaining how to contact or take over the holder. The token is never displayed.

The harness and session are locators, not proof that the session still exists or is awake. The idle duration is evidence of recorded activity, not a presence signal. Loom does not read the conversation, inspect harness state, or claim that a holder is dormant.

Why: the successor needs the actual available route back to the work, while a role such as `developer` alone does not identify a conversation and a later ledger write may have come from another session.

### Snapshot the initiating user without guessing

At initial order issuance, store `initiated_by` from the same available actor identity that authors the ledger write. Omit it when that identity is unknown. Preserve the snapshot during offline replay, just as `issued_from` is preserved. Historical orders without the field remain valid and display the initiating user as unavailable; Loom does not infer it from repository ownership, deliverable authorship, session text, or a later write.

This identity is provenance under Loom's existing trust model, not authentication. It names the user on whose behalf the order was initiated, so it can be matched against a later explicit human judgment; it does not identify every Agent or person who may contribute inside that session.

Why: an unavailable value must stay unavailable, and the initiating user must not drift when another conversation posts to the same requirement.

### Keep cooperative handover, stale takeover, and early forced takeover distinct

REQ-26's deliberate handover by the current holder remains the preferred relay and is outside this requirement. Existing `--takeover` after `stale_after_hours` remains available without a new human judgment: it says only that the recorded work has been quiet long enough to be suspected interrupted.

Before that timeout, `./loom order <ID> --as <role> --takeover` succeeds only when the command carries an explicit by-hand or by-proxy human judgment and that human exactly matches the occupied order's known `initiated_by`. A proxy uses Loom's established `LOOM_GATE_BY=<human>` mechanism; merely being the would-be successor, sharing the same role, harness, session, actor configuration, or having the token is not authorization. If the initiating user is unavailable or the supplied human differs, early takeover is refused; the choices remain contacting the holder, cooperative handover, or waiting for the normal stale threshold.

Why: early takeover is an exception chosen by the user who initiated the occupied work, not another timeout setting or an Agent's inference that the holder is asleep.

### Replace the order atomically and leave an audit trail

A successful early takeover performs the same ownership transfer as a stale takeover: reuse the requirement workspace, issue a fresh order with the successor's own source snapshot, and invalidate the predecessor token in the same ledger transaction. Record that this was an early forced takeover, the previous holder description, and `authorized_by`; keep the ledger judgment provenance (`by-hand` or `by-proxy`). A stale takeover remains labeled stale and records its quiet duration, without inventing an authorizer.

A refused attempt changes neither the order nor its token, claim, branch, workspace, or preparation state. Once replacement succeeds, a write using the old token receives the existing "order has been taken over" stop instruction.

Why: the current state must identify the new holder, while history must answer who displaced whom, under which rule, and who authorized an early displacement.

### Compatibility and scope

Old order records and integrations continue to work. Missing harness, session, or initiating-user metadata never blocks ordinary work, cooperative handover, or timeout-based takeover; it only prevents a claim that the missing locator is known and prevents early takeover when no initiating user can be matched.

This requirement adds no heartbeat, dormancy detector, automatic message to a session, conversation reader/opener, user authentication, permission system, token secrecy guarantee, historical backfill, or right for a different administrator to authorize early takeover. It exposes only metadata already available to the issuing process plus the ledger actor, and keeps project facts in the ledger even if the referenced conversation disappears.

### Acceptance direction

After confirmation, scenarios should cover holder details in `show` and occupied-order refusal; known, partially known, unknown, replayed, and historical order metadata; immutability across later writes; a matching initiating user authorizing early takeover both by hand and by proxy; absent or mismatched authorization being refused without side effects; unchanged stale takeover; atomic token invalidation and workspace reuse; and distinct audit records for cooperative, stale, and early forced transfers. These are coverage directions, not approved scenarios.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

