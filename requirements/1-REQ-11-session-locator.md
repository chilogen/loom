---
id: REQ-11
title: Record the session locator when issuing an order
status: wanted
priority: high
about: [order, session]
owner: developer
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-15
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

## Open questions <!-- @questions -->
- [x] Q-1 是否接受：人的终端通过 LOOM_HARNESS=terminal 显式声明；没有声明且识别不到工具来源的调用继续记为 unknown，不自动猜成人的终端？这是一项基于信任的来源声明，不是身份认证。 → 人亲自操作的终端和未支持的 harness 无法可靠区分，不要求区分，也不要求人为注入来源变量。已支持的 harness 自动识别；未识别统一记为 unknown，unknown 不表示人或 Agent。取消显式 terminal 声明方案，不新增人的注入平台或操作负担。此决策修正 Wanted 中早期的终端区分目标，其他设计仍待确认。（quantuzo，2026-11-15）

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft for human discussion; not yet confirmed. Human scope decision (quantuzo, 2026-11-15): automatically recognize supported harnesses; otherwise record unknown, without requiring a person to declare or inject their terminal identity. This explicitly supersedes the earlier Wanted sentence asking to distinguish a human terminal from an unsupported Agent. Only this scope constraint is decided; the remaining design still awaits confirmation.

This refines `design/posting.md`, “Two kinds of record, each recording one thing”, while preserving “Loom doesn't touch models” and “Trust first”.

### Record the actual source without making it a condition for posting

Each ledger write records the harness that invoked that write and its conversation identifier when available, continuing to use `Loom-Harness` and `Loom-Session`. The pair is a session locator: an opaque reference that the originating harness may use to find its conversation. Loom stores it and displays it; it never reads session messages, searches session files, verifies that a conversation still exists, or invents a conversation ID. A missing session is explicitly unavailable, not a fabricated “terminal session”. Missing source information does not prevent otherwise valid posting.

The git author, order role, harness/session, and source of a human judgment remain separate facts. A session locator is a traceability hint, not an authorization credential, proof of authorship, or replacement for the order token. Existing by-hand/by-proxy judgment semantics stay intact.

Why: work must survive a lost conversation. A useful reference improves traceability without making the ledger depend on a harness's private storage or availability.

### Extend the existing adapter metadata, independently of generated Skills

Current source already detects adapters shipped with the engine; detection is not limited to the project's `harnesses` list. That list selects generated adapter files. The gap is that Claude is currently the only shipped detector, not that every project must select all detectors.

Keep the existing explicit `LOOM_HARNESS` / `LOOM_SESSION` transport as an existing tool-integration mechanism for harnesses and wrappers that already know their context; it is not a mechanism for distinguishing a human terminal. Otherwise, use the detected adapter's metadata. Add a Codex adapter that recognizes `CODEX_THREAD_ID` and uses its value as the conversation identifier; the existing Claude detector/session declaration continues to work. Codex's adapter generates no files in this requirement. Shared Skills, role installation and broader harness integration belong to REQ-16 or their own requirements.

Use the verified Codex thread variable only; do not assume `CODEX_SESSION_ID` has interchangeable semantics. Codex thread metadata is observable in this environment and documented in the official exec-server source: https://github.com/openai/codex/blob/main/codex-rs/exec-server/README.md .

An explicit harness selection must not borrow a session from another detected harness. If several harnesses' automatic markers conflict and no explicit selection resolves them, record unknown source rather than silently choosing whichever adapter was enumerated first. Keep all consumers, including posting and checkpoint, on the same source-resolution rules.

Why: this is a small addition to an existing extension point. Traceability should work in a Codex shell even when the project generates only Claude files, without implementing the separate multi-harness Skill requirement.

### Unknown does not identify a human or an Agent

Supported harnesses provide their own process metadata, which Loom reads automatically. Without recognizable metadata, a person's terminal and an unsupported harness cannot be reliably distinguished. Both are recorded as `unknown`; unknown means only that the source was not identified. It does not mean human, Agent, or a separate terminal identity.

Do not infer a human from a TTY, a git user name, the absence of known harness variables, or absence of an order token. Do not require a person to inject environment variables, use a special terminal entry, or operate a separate injection platform. The proposed explicit terminal declaration is removed. An existing order role or human judgment provenance remains its own separately recorded fact, not evidence resolving an unknown harness. Missing source or session metadata does not block otherwise valid posting.

Why: the human explicitly chose to accept this identification boundary without adding an operation burden or building another platform. Honest unknown metadata is sufficient.

### An order records where it was issued, not a guessed future executor

Store an optional `issued_from` source snapshot (harness and session identifier when known) in the existing order record and return the same metadata in the order JSON. A harness taking an order in its current conversation can supply that context through the existing environment transport. Old order records with no snapshot remain readable. Unknown information stays unknown or absent.

This snapshot describes the caller issuing the order. With direct interactive taking, that is normally the executing conversation. With `./loom run`, issuing can happen before an executor conversation exists: the issuer's terminal or conversation must never be presented as the executor's session. Every later write therefore resolves and records its own actual context; it does not copy the order's `issued_from` snapshot. Taking over creates the replacement order's snapshot while the prior order and its origin remain in ledger history. Changing conversations does not itself invalidate or replace a still-valid token.

At the launch boundary, clear the launcher's Loom source overrides and registered harness detection/session markers from the child environment so they cannot masquerade as the new executor. The launched harness or its configured wrapper supplies the child's actual metadata. An executor that exposes none remains unknown. Preserve the separate order token and execution configuration. Apply this to the current serial launcher and preserve the same contract when REQ-5 changes dispatch.

Why: the creator of an order and the process later executing it are not necessarily the same participant. Storing their relationship must not turn the parent conversation into a false source for all child work.

### Make the recorded source visible, preserve it across replay

Use `./loom history <ID>` as the minimal human-readable tracing entry: each ledger row shows harness and conversation identifier when known, with an unrecognized source shown as unknown and no claim that unknown is human or Agent. Do not fold entries from different harness/session sources into one row. The history continues to be computed from ledger commits. A session ID is shown as data, not executed as a shell command or treated as an automatically trusted URL. Automatic resume/open controls and new page views are outside this requirement.

Checkpoint uses the same current-source resolution, so Codex can find writes from its own conversation. Preserve its existing author/time fallback when no conversation identifier is available. Where a harness is known, matching must keep harness and session together rather than treating equal strings from two harnesses as one conversation. Existing explicit session-only invocations retain their legacy behavior.

Offline replay preserves the original write's source, including unavailable session information and the order's original issuance metadata. It must not attribute old writes to the machine, harness or session performing synchronization. Existing history is left unchanged: older unknown sources are not reconstructed by guessing from dates, authors or current sessions. The original ledger remains the detailed source of traceability for existing merge pointers.

Why: writing an identifier is useful only if a person can see it, and replay or display must not erase the distinction that was recorded.

### Acceptance direction and scope

After human confirmation, scenarios should cover automatic Claude/Codex detection without selecting generated harness files; explicit source selection and conflicting/unknown markers; a human terminal and unsupported harness both remaining unknown without any declaration requirement; direct issuance versus dispatch from another conversation; launch environment isolation; takeover and old order compatibility; history visibility without cross-session folding; checkpoint separation; and replay preserving original source, including an absent session. These are coverage obligations, not approved or implemented scenarios.

This is a bounded traceability change using the existing order, adapter and ledger mechanisms. It adds no session-content reader, historical backfill, identity authentication system, MCP server, automatic conversation opener, or multi-harness Skill generation. It does not depend on REQ-5 being implemented first. The human has decided that unsupported sources remain unknown and that people need no terminal declaration or injection platform; the rest of this draft still awaits design confirmation.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

