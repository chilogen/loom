---
id: REQ-11
title: Record the session locator when issuing an order
status: done
priority: high
about: [order, session]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-15
basis_design: a10ba74b5fe09e3f
basis_scenarios: 861222cea880b9eb
merged: main@bd7b1b130018
---

# REQ-11 Record the session locator when issuing an order

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

In the design, when a harness issues an order it can give `./loom` a session locator, which `./loom` only stores and never reads, for that harness's interface to jump back to the session. There's nowhere to store it now.

Added 2026-11-14 (quantuzo): ledger commits record which harness and session posted them (`Loom-Harness`, `Loom-Session`), detected only through the adapters a project declares; only Claude Code has one. So postings from Codex (all of REQ-24's second half) and from a plain terminal record `Loom-Harness: unknown` and no session: 9 of the ledger's commits so far, and their conversations can't be traced back. Wanted: every posting says which harness and session it came from, Codex included, and a posting from a human's own terminal is told apart from an unknown Agent.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 把需求11提升为高优先级 (quantuzo)
- 2026-11-15 需求11是不是一个比较简单的需求，如果是的话，开一个独立的subagent，完成需求11的设计，把它的设计方案用直白的语言告诉我，我们先讨论一下 (quantuzo)
- 2026-11-15 结合claude和codex会自己设置变量这一个点，人亲自在终端里操作和未支持的harness永远没法区分，因为没有办法识别，我们也不可能单独给人操作开发一个注入环境变量的平台 (quantuzo)
- 2026-11-15 第一点没有问题，但是第二点，有时候一件事可能多个agent多个session一起做，当前方案下会变成什么样？还是说不影响，一件事多个账本记录本身就能承担独立记录 (quantuzo)
- 2026-11-15 所以出现问题的指示这种主agent调度subagent的情况是吧，那我觉得可以不用管，忠实记录就好，我们估计没这么精细的需要还需要记录到每个subagent，这样的话还能简化设计和实现 (quantuzo)
- 2026-11-15 需求11的设计已经接受，继续推进 (quantuzo)
- 2026-11-15 开始需求11的落地实现 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 是否接受：人的终端通过 LOOM_HARNESS=terminal 显式声明；没有声明且识别不到工具来源的调用继续记为 unknown，不自动猜成人的终端？这是一项基于信任的来源声明，不是身份认证。 → 人亲自操作的终端和未支持的 harness 无法可靠区分，不要求区分，也不要求人为注入来源变量。已支持的 harness 自动识别；未识别统一记为 unknown，unknown 不表示人或 Agent。取消显式 terminal 声明方案，不新增人的注入平台或操作负担。此决策修正 Wanted 中早期的终端区分目标，其他设计仍待确认。（quantuzo，2026-11-15）

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft for human discussion; not yet confirmed. This refines `design/posting.md`, “Two kinds of record, each recording one thing”, under “Trust first” and “Loom doesn't touch models”.

Human scope decisions (quantuzo, 2026-11-15):
- A person's terminal and an unsupported harness need not be distinguished. Unrecognized sources stay unknown; people need no variable injection or special entry. This supersedes the earlier Wanted sentence requiring that distinction.
- This requirement provides readable source/session identifiers in history, without a click-to-open conversation feature.
- Record the metadata available to the process posting to Loom. Do not identify every subagent or reconstruct who contributed behind a posting. When a main Agent posts a combined result, that posting records the main Agent's available source. These scope decisions do not confirm the whole design or approve scenarios.

### Read the source metadata already supplied by the caller

Continue using `Loom-Harness` and `Loom-Session` on ledger writes. Preserve the existing explicit `LOOM_HARNESS` / `LOOM_SESSION` mechanism for tool integration; otherwise read the detected adapter's environment metadata. Retain Claude detection and add a Codex detector using the verified `CODEX_THREAD_ID` as its conversation identifier. Codex's adapter generates no files here; shared Skills and broader harness setup belong to REQ-16.

Detection is independent of the project's `harnesses` selection for generated configuration files. An explicit harness selection must not borrow a different harness's session. Ambiguous automatic harness markers without an explicit selection produce unknown rather than an arbitrary adapter choice. Unknown means only unrecognized source; absent sessions remain unavailable. Missing metadata never blocks otherwise valid posting.

Why: reuse the existing adapter and ledger mechanism, with no requirement that a model or human remember to declare their identity. Do not assume `CODEX_SESSION_ID` is interchangeable with the documented thread identifier. Codex reference: https://github.com/openai/codex/blob/main/codex-rs/exec-server/README.md .

### Record postings, not every participant behind them

Each write records the source metadata visible to that write. Different conversations posting to the same deliverable produce separate ledger records with their respective metadata. If several Agents share a provided session identifier, retain that identifier. If subagents return results to a main Agent and only the main Agent posts, record the main Agent's available metadata; do not infer or attach a participant list.

Do not create subagent identifiers, parent-child relationships, process ancestry discovery, executor registration, or special launch-environment cleanup to distinguish subagent sessions. Inherited or shared metadata is not a promise that Loom identified each actual participant. This requirement does not modify the launcher to manufacture a finer attribution. Existing order tokens, roles and claiming rules remain separate and unchanged.

Why: the human explicitly accepted the metadata granularity supplied by the tools. The ledger records the posting, not an inferred account of all work behind it.

### Keep the order's initial source and each later write separate

Store an optional `issued_from` snapshot of the available harness/session metadata in the existing order record and return it in the order JSON. It describes where the order was issued, not a prediction of which future conversation will execute it. Later writes resolve their own available metadata instead of copying `issued_from`. A replacement order records its own initial source; earlier records remain in ledger history. Old order records lacking this metadata remain readable.

Why: one deliverable may be worked on from several conversations. An initial reference must not bind all later work to the first session.

### Make sources readable without adding a conversation service

`./loom history <ID>` shows the harness and available conversation identifier for each ledger row. Entries with different harness/session metadata are not folded into one row. Checkpoint uses the same source detection, matching the harness/session pair when the harness is known; preserve its existing fallback when no session is available and compatibility with existing explicit session-only calls.

Offline replay preserves the original posting's metadata, including unavailable sessions and the order's initial source, rather than replacing it with the synchronizer's environment. Old unknown records are not guessed or rewritten. Loom stores and displays identifiers only: it does not read chats, search session files, verify that a conversation still exists, or guarantee that a deleted or machine-local chat can be reopened.

Why: traceability needs a visible and stable reference, while project facts remain in the ledger and work records even if conversations disappear.

### Acceptance direction

After design confirmation, scenarios should cover existing Claude and new Codex detection; detection independent of generated adapter files; explicit, ambiguous and unknown source metadata; missing sessions without blocking posting; several sessions posting to one deliverable; shared session metadata retained without synthetic subagent identities; order issuance metadata separate from later writes, with old-order compatibility; history without cross-session folding; checkpoint matching; and replay retaining original provenance. These are coverage directions, not approved or implemented scenarios.

No per-subagent tracking, special launcher attribution, human-terminal identification platform, historical backfill, identity authentication, new page view or automatic conversation opener is part of this requirement. No implementation has started; the remaining design awaits human confirmation.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Awaiting human approval. The Python scripts below are executable proposals; their `# Approved:` headers are intentionally empty. They accept the confirmed Design without changing its scope or starting implementation.

- `scenarios/todo/posting-source-metadata.py`: Claude and Codex supply their harness/session automatically even when no harness files are generated; explicit integration metadata works, conflicting automatic markers stay unknown, unavailable sessions do not block posting, and an unrecognized terminal/tool is not guessed to be human or Agent.
- `scenarios/todo/order-source-is-initial.py`: order JSON and its stored record retain the issuance source, later writes can come from another conversation without rewriting that reference, a valid historical-format order without `issued_from` still posts successfully, and takeover records the replacement source, invalidates the old token and preserves the original snapshot in history.
- `scenarios/todo/history-keeps-posting-sessions.py`: several conversations may post to one deliverable; history shows their harness/session and does not fold different sources together, while shared session metadata is retained without inventing subagent or participant identities.
- `scenarios/todo/checkpoint-matches-source-session.py`: checkpoint separates identical session strings belonging to different harnesses, recognizes automatic Codex metadata, preserves explicit-session-only and no-session fallbacks, and writes nothing.
- `scenarios/todo/replay-preserves-posting-source.py`: after another machine advances the remote ledger, replay keeps each offline posting's original source, including missing sessions and unknown origins, and preserves the order's initial source and token instead of assigning the synchronizer's conversation.

The old-order scenario constructs a minimal historical-format order only in its disposable test repository. It does not modify the development ledger or depend on a separately installed historical engine. No launcher cleanup, per-subagent attribution, terminal-identification platform, session reader or conversation opener is accepted by these scenarios.

