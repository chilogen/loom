---
id: REQ-41
title: Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here
status: done
priority:
about: [snag]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: []
created: 2026-11-19
updated: 2026-11-20
basis_design: e3be26773bdfb307
basis_scenarios: 5c16e9417b96a8b2
merged: main@3fa3b641b0bd
---

# REQ-41 Sending a snag upstream is only half a loop: dedupe, sync the outcome back, intake it here

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Current state: a local snag can be sent to an upstream GitHub issue, but send does not reliably deduplicate, the receiving Loom repository does not intake the issue, closing upstream carries no enforceable fixed/duplicate/not-planned protocol, and downstream upgrade does not bring the conclusion back or prove the fix is in use. A snag can therefore remain sent forever even after upstream fixed it, merged it as a duplicate, or declined it.

Wanted: one generic synchronization loop connects the downstream snag, the upstream issue and the receiving Loom ledger. Sending performs bounded directed searches and asks a human to link or explicitly create; it never scans all repository issues or repeats an uncertain create. The receiver bootstraps only the current open protocol inbox, then imports changes through a durable overlapping watermark. Upstream closure publishes a reason and, for a fix, the released version and commit; duplicate chains reach their canonical outcome; downstream upgrade verifies the fix is in the engine now used and presents the original acceptance judgment. Network and ledger failures are retryable without duplicate issues, skipped cursor ranges or partial intake, and the mechanism is not specific to game projects.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-19 如果snag就是issue，也没有我们自己的项目之间同步机制，我觉得就不要造概念，就用issue好了 (quantuzo)
- 2026-11-19 当前提issue的时候也没有搜索有没有相似issue，很容易造成issue爆炸 (quantuzo)
- 2026-11-19 实际的项目仓库还等着snag验收，如果我们不修复，或者是因为重复了，我们合并修复了，项目仓库里就会一直卡着这个验收项对吗？ (quantuzo)
- 2026-11-19 开一个需求，再开一个独立的subagent去完成设计 (quantuzo)
- 2026-11-19 1 2没有问题 (quantuzo)
- 2026-11-19 上游不管什么原因关闭issue，都应该有一个原因，不管是重复还是合并修复或者是决定不改，下游应该从同一个issue中获取这个结论，如果改动的话issue自然需要关闭，就能指向修复版本，下游当然就可以用这个版本验证关闭，即使是重复也能一路往上找到最终的那个修复记录 (quantuzo)
- 2026-11-19 框架仓库不应该每次主动去拉取issue，应该是有一个进入工作状态命令，例如当前的setup，就应该把所有issue同步好，但是同步下来放在哪里呢 (quantuzo)
- 2026-11-20 下游提snap，但是框架开发仓库没有感知，本仓库修复完成后，下游也没有感知，整体缺乏这个完整闭环。这个问题本质上是通用问题，不要局限在游戏开发。 (quantuzo)
- 2026-11-20 核心是这个同步机制具体的设计，不能只是一些通用的概念，你具体打算怎么实现 (quantuzo)
- 2026-11-20 你去接手另一个执行者，写入这部分设计吧，他已经休眠了，这个活之后由你来接手，看看还有没有什么带决事项，否则可以继续推进了 (quantuzo)
- 2026-11-20 看看需求41，没有开发完成的话你开一个subagent接受开发 (quantuzo)
- 2026-11-20 拉取所有issue吗，那之后所有的issue会很多的，这个方案不太合理 (quantuzo)
- 2026-11-20 当前设计我觉得没有问题了，可以推进落地，如果要具体写代码开启subagent去执行 (quantuzo)
- 2026-11-20 一个commit可能同时修复好多个问题吗？不行的话，一个发布肯定可以同时修复好多问题，这个时候下游是怎么映射到自己提的问题被修复了呢 (quantuzo)
- 2026-11-20 确认设计，批准场景，然后开一个subagent去落地实现吧 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Does the snag concept stay? It carries two things a bare issue doesn't: the Agent writes it locally with no GitHub identity or external side effect, and handing it over is a human's decision (loom.gate-human). If it goes, what replaces the human gate? → Keep the snag — accepted the recommendation: the snag stays the downstream end of the thread (an Agent writes it locally with no GitHub identity or side effect; handing it over stays the human's call), and the loop this requirement builds is its mechanism. (quantuzo: "1 2没有问题", 2026-11-19)
- [x] Q-2 How is a duplicate avoided when sending? core/tools/snag.py runs gh issue create with no prior search, and the title uses the downstream-local ID ([SNAG-1]), which collides across projects. Search before creating? A different title scheme? → Accepted, dedupe option A: the issue title drops the downstream ID ([SNAG-x]; the ID lives in the body and sent_to), send searches before creating and shows the candidates, and a duplicate links the snag to the existing issue instead of creating a new one. (quantuzo: "1 2没有问题", 2026-11-19)
- [x] Q-3 How does the upstream outcome reach the downstream ledger? Nothing syncs: the snag stays sent until a human manually marks it fixed/dropped (core's inbox says set to fixed once upstream fixes it and ./loom upgrade runs, and nothing verifies a fix actually references the ID). Auto-close on upgrade with proof? A reminder? Keep it manual? → The human's direction: whatever the reason an issue is closed — duplicate, or fixed, or decided not to fix — the closure carries the reason; the downstream takes this conclusion from the same issue. When there is a fix, the issue closes and points at the fixing version, and the downstream verifies with that version and closes; when it's a duplicate, the downstream follows the duplicate chain up to the final fix record. Left open: who confirms the downstream close — a human against the @accept, or a mechanical check — see Q-5. (quantuzo, 2026-11-19: 上游不管什么原因关闭issue，都应该有一个原因，不管是重复还是合并修复或者是决定不改，下游应该从同一个issue中获取这个结论，如果改动的话issue自然需要关闭，就能指向修复版本，下游当然就可以用这个版本验证关闭，即使是重复也能一路往上找到最终的那个修复记录)
- [x] Q-4 How does the framework repo intake a received issue? GitHub issue #1 has no counterpart in this repo's ledger. Auto-create a local SNAG/REQ? A receive command? And should a fix be required to reference the snag ID, verified somehow? → The human's direction: the framework repository does not pull issues one at a time; the command that enters working state (today ./loom setup) syncs all issues at once. Left open: where the synced issues land — see Q-6 — and the sync's order with ledger writes and its failure handling — see Q-7. (quantuzo, 2026-11-19: 框架仓库不应该每次主动去拉取issue，应该是有一个进入工作状态命令，例如当前的setup，就应该把所有issue同步好，但是同步下来放在哪里呢)
- [x] Q-5 Q-3’s remaining choice: the upgrade has the issue’s conclusion (closed, with its reason, the pointed-at version, the referencing commit in range) — who closes the downstream snag then? A human confirming against the snag’s own @accept (a gate on the transition from sent to fixed/dropped, like the requirement gates), or a purely mechanical check? And does the @accept still gate the close? → 接受推荐：机械证据通过后，仍由人依据下游 snag 自己的 @accept 确认 fixed；上游 not_planned 也只提供结论，由人决定 dropped。@accept 继续作为关闭关卡。（quantuzo：全部接受）
- [x] Q-6 Q-4's remaining choice: where do the issues the working-state command syncs land? Mirror each into a local open snag (the two directions share the snag kind)? A separate staging area of its own? Straight into the requirement candidate list? → 接受推荐：同步来的 Issue 先镜像为本地 direction=received、status=open 的 snag，再由人路由到 requirement 或作 duplicate/not-planned 处理；不新增 staging kind，也不直接创建 requirement。（quantuzo：全部接受）
- [x] Q-7 Q-4's remaining choice: in the working-state sync, what order between fetching the issues and writing the ledger, and what happens when one side fails? Fetch all first, then one ledger transaction (a failed fetch leaves the ledger untouched, a re-run adds only what's new)? Or per-issue fetch-and-write interleaved (partial intake on failure)? → 接受推荐：先完整分页拉取并在内存中校验全部输入，再用一次 ledger transaction 创建所有缺失镜像；任何拉取或校验失败都不修改 ledger，重跑只补新增项。（quantuzo：全部接受）

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Revised after the multi-issue mapping question; awaiting renewed human confirmation. Scenarios remain proposed and unapproved.

The concrete protocol is in `design/snags.md`:

- **The GitHub record** defines a stable random source key and searchable fingerprint, the versioned `loom-snag:v1` body marker, `loom-snag-outcome:v1` fixed/duplicate/not-planned records, the issue URL as the cross-repository identity, and rejection of closed issues with no outcome.
- **Sending and deduplication** defines directed exact-fingerprint Search instead of an issue inventory; a prepared/dispatched outbox that never repeats an uncertain create despite Search index lag; at most four 20-result similarity queries producing at most 80 unique issues for deterministic local SequenceMatcher/Jaccard scoring with a CJK bigram fallback; explainable candidates; and human-gated `--link`/`--create`.
- **Receiving at the working-state boundary** bootstraps only current open labeled issues, then uses the Issues API `since` watermark with a ten-minute overlap. The cursor advances only in the transaction that applies the complete bounded batch; URL deduplication, batch ceilings, reopen, missing URLs and protocol-label drift have explicit behavior.
- **Landing records the fix; release publishes it** permits repeated `Loom-Fixes-Snag` URL trailers, preserving them as a list rather than a one-value map. A commit may fix several issues and a release may contain several fixing commits; released reconciliation publishes one outcome per tracked issue URL, so the same commit/version can appear in several outcomes.
- **Upgrade reconciles the downstream end** starts from each local `issue_url`, follows only its duplicate chain, verifies that terminal outcome commit against the locked engine, and never guesses a local fix by scanning a version or commit.
- **Retry and transaction rules** make each bounded receive batch all-or-nothing and outcome publication replay-safe without scanning closed history.
- **End-to-end example** walks one report through send, intake, requirement, landing, release, upgrade and downstream acceptance.

The revision fixes four invalid assumptions in earlier drafts: GitHub `stateReason` cannot express the required protocol; landing happens before a release version exists; a local `SNAG-x` cannot identify a thread across projects; and scanning every labeled issue does not scale. The design therefore uses structured outcomes, separates landing from release, uses issue URLs as repeated commit edges, and combines bounded directed Search with incremental receive cursors.

All open choices are now decided:

- **Q-5:** mechanical evidence does not close the downstream snag; a human still confirms fixed against its `@accept`, or decides dropped after not-planned.
- **Q-6:** an imported Issue becomes a local `direction=received`, `status=open` snag before human routing; there is no staging kind and no automatic requirement.
- **Q-7:** each bounded receive batch is completely fetched and validated before one ledger transaction; failure leaves the ledger and watermark untouched, and retry deduplicates by URL.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- `snag-send-bounds-duplicate-search.py`: send uses only bounded directed searches, presents explainable scored candidates without creating, and records only the issue a human explicitly links.
- `snag-send-recovers-an-uncertain-create.py`: a stable prepared/dispatched outbox recovers an ambiguously successful create by source fingerprint and never emits a second create.
- `snag-receive-uses-an-overlapping-watermark.py`: setup bootstraps current open snag issues, then imports only changes through an overlapping watermark that does not advance on fetch or ledger failure.
- `snag-release-publishes-the-fixed-outcome.py`: one landing commit can preserve several issue trailers, and one release containing several fixing commits publishes a separate version/commit outcome for every tracked issue URL.
- `snag-upgrade-follows-duplicate-and-waits-for-acceptance.py`: downstream upgrade follows its own issue URL and duplicate chain, verifies the terminal fix commit is in the locked engine, and presents evidence while a human still decides the original Acceptance.

