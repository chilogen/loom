---
id: REQ-45
title: An occupied order identifies its holder and lets the initiating user authorize an early takeover
status: done
priority:
about: [order, claim, session, takeover, handover]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: [REQ-11, REQ-26]
created: 2026-11-20
updated: 2026-11-20
basis_design: 563a5e28f661a33e
basis_scenarios: e8461837613f12e0
merged: main@ea7afa71c1b8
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
Draft for human confirmation. This extends REQ-11's immutable order-source snapshot and complements REQ-26's cooperative handover; it does not change either requirement's meaning.

The REQ-43 reconstruction does not make this requirement unnecessary. `./loom history`, Git history, and `git worktree list` expose separate clues, but none says which clue is current, which source performed the latest activity, whether a path is usable from this machine, or who can authorize an override. REQ-45 makes those distinctions explicit instead of promoting a reconstruction into a verified holder.

### Expose one structured occupancy record, with evidence qualified

While an order is active, `./loom show <ID>` and a refused `./loom order` expose the same structured occupancy record. It contains:

- the role and order issue time;
- REQ-11's immutable `issued_from` harness/session, labeled **issuing source**, never current holder;
- the available initiating-user identity and how Loom obtained it;
- the latest observed activity time and activity kind;
- the harness/session source of that activity only when the activity itself supplied one;
- the requirement branch and an available work location, including the machine locator and workspace path when known; and
- the idle duration used by takeover policy.

The order token is never displayed. Missing fields remain explicitly unavailable. A session identifier is a contact locator, a machine/path is a location clue, and an activity timestamp is evidence that something happened; none is presented as proof that a session is alive, awake, reachable, or still executing the order. The record is called occupancy, not current-holder identity, because Loom cannot verify the latter without a live presence protocol.

Why: a successor should not have to join history rows, worktree state, and Git activity by hand, and Loom must not turn those clues into a stronger claim than they support.

### Keep issuance, sourced activity, and unsourced activity separate

`issued_from` never changes. When a write carrying the valid order token reaches Loom, update the occupancy's latest activity with that write's timestamp and its actual posting-source harness/session. A write to the deliverable without the order token is not attributed to the occupant and does not replace this sourced activity.

Branch commits and workspace changes may be newer evidence of work. They update the displayed latest activity time and kind when Loom can observe them, but they do not inherit the issuing source or the last posting source: if that event did not carry harness/session provenance, its source is unavailable. The structured record therefore preserves the most recent sourced activity separately when a newer unsourced event exists.

Use the same latest observable activity basis for the displayed idle duration and the stale-takeover decision. Local unsaved workspace activity is visible only on the machine that can inspect that workspace; committed branch activity and ledger activity become visible elsewhere only after their normal Git/ledger synchronization. The record says which scope supplied each observation rather than promising cross-machine liveness.

Why: “last activity” must not show one clock while takeover uses another, and a newer file or commit must not be falsely attributed to an older AI session.

### Record work location as a locator, not a portability promise

On successful order issuance, retain the branch plus the available machine and workspace locator returned for that order. A local path is labeled local to its recorded machine. If only the branch is portable, show only the branch as portable; if the machine or path is unknown, omit it. A replacement order records its own work locator while retaining the displaced occupancy in the takeover audit.

Loom exposes these locators so a human or harness can contact or navigate to the work using capabilities it already has. Loom does not itself open a remote filesystem, read a conversation, send a message, or wake a session.

Why: the REQ-43 reconstruction found a local worktree, but the same inference is unsafe on another machine and should be qualified at the source.

### Snapshot the initiating user without guessing

At initial order issuance, store `initiated_by` from the available ledger actor identity and label its provenance as ledger actor. Omit it when that identity is unknown. Preserve the snapshot during offline replay, just as `issued_from` is preserved. Historical orders without the field remain valid and display the initiating user as unavailable; Loom does not infer it from repository ownership, deliverable authorship, session text, or a later write.

This identity follows Loom's existing trust model; it is provenance, not authentication. It names the user on whose behalf the order was initiated for the purpose of later matching an explicit human judgment. It does not identify every Agent or person that may contribute inside the issuing or later activity session.

Why: an unavailable value must stay unavailable, and the authority attached to an occupied order must not drift with subsequent activity.

### Keep cooperative handover, stale takeover, and early forced takeover distinct

REQ-26's deliberate handover by the current holder remains the preferred relay and is outside this requirement. Existing `--takeover` after `stale_after_hours` remains available without a new human judgment. Its quiet duration is computed from the same qualified latest-activity record shown to the successor.

Before that timeout, `./loom order <ID> --as <role> --takeover` succeeds only when the command carries an explicit by-hand or by-proxy human judgment and that human exactly matches the occupied order's known `initiated_by`. A proxy uses Loom's established `LOOM_GATE_BY=<human>` mechanism. Sharing the same role, harness, session, actor configuration, workspace, or token is not authorization. If `initiated_by` is unavailable or the supplied human differs, early takeover is refused; the remaining choices are contacting the available locator, cooperative handover, or waiting for the stale threshold.

Why: early takeover is an exception chosen by the initiating user, not an Agent's inference from incomplete evidence that the holder is dormant.

### Replace atomically and preserve the displaced evidence

A successful early takeover performs the same ownership transfer as a stale takeover: reuse the requirement branch/workspace when available, issue a fresh order with the successor's own issuance and work-location snapshots, and invalidate the predecessor token in the same ledger transaction. Record the displaced occupancy snapshot, transfer kind (`handover`, `stale takeover`, or `early forced takeover`), and, for an early takeover, `authorized_by` plus its by-hand/by-proxy provenance. A stale takeover records its quiet duration without inventing an authorizer.

A refused attempt changes neither order, token, claim, branch, workspace, preparation state, nor activity record. Once replacement succeeds, a write using the old token receives the existing “order has been taken over” stop instruction.

Why: current occupancy must point at the replacement while history still answers what evidence was displaced, under which rule, and who authorized an early displacement.

### Compatibility and scope

Old orders and integrations continue to work. Missing harness, session, machine, path, activity-source, or initiating-user metadata never blocks ordinary work, cooperative handover, or timeout-based takeover. Missing `initiated_by` prevents only early forced takeover, because no initiating user can be matched.

This requirement adds no heartbeat, live-session verification, dormancy detector, automatic contact or wake operation, conversation reader/opener, remote-filesystem access, user authentication, permission system, token secrecy guarantee, or historical backfill. A future presence or messaging capability may enrich the structured record, but the evidence qualifications remain valid.

### Acceptance direction

After confirmation, scenarios should cover the shared structured view in `show` and occupied-order refusal; issuing source versus current-holder wording; known, partial, unknown, replayed, and historical metadata; token-authenticated sourced activity versus newer unsourced branch/workspace activity; consistent idle and stale calculations; local and cross-machine location qualification; immutability across unrelated writes; matching initiating-user authorization by hand and by proxy; absent or mismatched authorization refused without side effects; unchanged stale takeover; atomic old-token invalidation and workspace reuse; and distinct audit records for cooperative, stale, and early forced transfers. These are coverage directions, not approved scenarios.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Awaiting human approval. These executable Python proposals have empty `# Approved:` headers and describe the confirmed design without starting implementation.

- `order-occupancy-is-qualified.py`: an occupied order presents the same token-free, explicitly qualified occupancy in `show` and refusal; issuance, token-authenticated activity, newer unsourced Git work, initiating user, and machine-local workspace remain distinct rather than becoming a claimed current holder.
- `order-activity-drives-takeover.py`: the displayed latest activity and stale-takeover guard use one evidence clock; a too-early refusal changes nothing, while ordinary stale takeover still reuses the workspace and invalidates the old token without inventing human authorization.
- `initiating-user-authorizes-early-takeover.py`: before staleness, missing or mismatched authorization is refused without side effects; the known initiating user may authorize by proxy or by hand, atomically replacing the token and recording the displaced occupancy and judgment provenance.
- `occupancy-metadata-is-compatible.py`: offline replay retains the original occupancy rather than the synchronizer's identity; historical orders without new fields remain usable and honestly unavailable, cannot be forced early by an unmatchable user, and retain ordinary stale takeover.

No heartbeat, live-session claim, automatic contact/wake operation, conversation access, remote-filesystem access, authentication system, historical backfill, or token disclosure is accepted by these scenarios.

