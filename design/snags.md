# The snag and its issue are one synchronized thread

Status: draft awaiting human confirmation. Q-1…Q-7 are decided and the protocol below incorporates all seven answers. No scenario or implementation starts until the whole design is confirmed.

## Essence

A snag is one thread with a local end in each participating Loom ledger and a transport record on GitHub. A downstream Agent can write the local snag without a GitHub identity or side effect; a human decides whether it crosses the boundary. Once sent, the GitHub issue URL is the stable identity shared by every repository. The receiving repository imports that issue at its normal working-state entry, routes it into local work by human judgment, and later publishes one machine-readable conclusion back to the same issue. Every downstream repository following that issue reads the same conclusion, follows duplicate links to their terminal issue, verifies a fixed commit is actually in the engine it now uses, and then asks a human to accept the original local `@accept`.

This is a protocol, not a convention. The issue body and outcome carry versioned machine-readable records; sync is idempotent; network work never runs inside a replayable ledger transaction; and every failed half of an external/local write is recoverable by running sync again.

Why: today `snag send` creates an issue and forgets the other end. The upstream repository does not intake it, a landing cannot reliably identify the originating thread, GitHub closure does not carry enough reason, and upgrade cannot prove that the fix reached the downstream project. The missing piece is one synchronization protocol spanning send, working-state intake, landing, release and upgrade.

## The GitHub record

### The issue URL, not a local SNAG ID, identifies the thread

Local `SNAG-x` identifiers are unique only inside one ledger, so neither an issue title nor a cross-repository commit may use one as the global key. A sent or received snag stores `issue_url`; existing `sent_to` values remain readable as the old name and migrate to `issue_url` when next written. A received snag also records `direction=received`; a locally reported snag records `direction=reported`. Unknown direction on an old record means reported.

The issue title is the human title with no `[SNAG-x]` prefix. The issue receives a `loom:snag` label and a marker in its body:

```html
<!-- loom-snag:v1
{"source_key":"ls1_8d3f2a7c41b64c2ca8b02e11d7759a60","source_repo":"owner/project","source_id":"SNAG-7","source_commit":"<commit>","loom_version":"v0.4.0"}
-->
Loom source: loomsource_ls1_8d3f2a7c41b64c2ca8b02e11d7759a60
```

On the first authorized send, one ledger transaction generates `source_key` with `secrets.token_hex(16)`, stores it on the local snag and moves it to `sending` before any create request can be dispatched. The ASCII `loomsource_<source_key>` fingerprint is present as searchable body text because GitHub Search is the directed recovery index; `source_repo` and `source_id` remain human provenance, not the retry key. The key never changes on retry. After creation or linking, the issue URL becomes the thread identity. Several downstream snags may intentionally link to the same issue; upstream imports one local received snag per issue URL, not one per reporter.

Why: a URL is globally unambiguous and already names the fact both ends can fetch. The local ID remains useful provenance in the marker but cannot prove cross-project identity.

### One structured outcome is authoritative

GitHub's `stateReason` distinguishes only coarse completed/not-planned states and cannot represent a duplicate chain or a fixing version. Therefore closing through Loom writes one versioned marker in an issue comment and then closes the issue:

```html
<!-- loom-snag-outcome:v1
{"outcome":"fixed","version":"v0.5.0","commit":"<sha>","requirement":"REQ-41"}
-->
```

The other terminal records are:

```json
{"outcome":"duplicate","canonical":"https://github.com/owner/repo/issues/18"}
```

```json
{"outcome":"not_planned","decided_by":"<human>","reason":"<reason>"}
```

The marker is the machine-readable conclusion; surrounding prose explains it to people. Sync rejects conflicting outcome markers. An issue closed directly on GitHub without one is reported as `closed_without_outcome` and never guessed from `stateReason`. A duplicate is followed at read time, with cycle detection and a finite hop limit, until it reaches fixed or not-planned.

Why: the issue remains the single source of the upstream conclusion, while the protocol can distinguish every reason the human required.

## Sending and deduplication

`./loom snag send SNAG-7` never inventories the repository. It prepares the stable source key in the local ledger, then makes bounded GitHub Search requests scoped by `repo:<owner/name> is:issue label:loom:snag`.

### Exact retry lookup and the sending outbox

The exact query adds `in:body "loomsource_<source_key>"` and requests at most 10 results. Each returned issue is fetched by number and its structured marker is parsed; search text alone never establishes identity. Zero verified matches means no indexed result, one means reuse that URL and finish the local transition to `sent`, and more than one is a protocol conflict that stops without another create. A human selects a canonical issue and closes the others as duplicates.

GitHub Search is an eventually consistent index, so "zero matches" has two different meanings:

- In `sending/prepared`, no create has ever been dispatched for this source key. An absent exact result permits bounded similarity search and, if it finds no candidate, the first create attempt.
- Immediately before calling GitHub create, a ledger transaction changes the outbox phase to `sending/dispatched` and records `dispatched_at`. From that point, an absent search result never permits another automatic create: the request may have succeeded while its response was lost or before Search indexed it. Setup and `snag send` retry the exact query; they also inspect at most 200 labeled issues updated since `dispatched_at - 10 minutes` through the repository Issues API, parsing bodies directly rather than trusting Search. A found marker completes `sent`.

If neither lookup finds the issue, the snag remains `sending/dispatched` and reports an uncertain delivery. The human may provide the issue URL through `--link`; Loom does not reset that source key to prepared and never issues another create after an ambiguous dispatch. If GitHub certainly rejected the request before accepting an issue, the command records that response and returns to `sending/prepared`. Ambiguous transport failures stay dispatched until the created issue becomes discoverable or a human links the thread to an existing canonical issue.

`incomplete_results=true`, a rate-limit response or any failed Search/Issues page is not an empty result: it stops the send. This matters for exact recovery; an incomplete index answer cannot authorize creation.

### Bounded similarity candidates

Similarity search runs only from `sending/prepared`. It issues at most four Search API requests, each for the first 20 results only:

1. One quoted normalized full-title query with `in:title`.
2. Up to three distinct query terms. For whitespace-separated titles these are the three longest retained alphanumeric tokens (ties sort lexically). For a CJK or other space-less title they are deterministic four-code-point windows at the start, middle and end of the alphanumeric title; duplicate windows are removed.

Every query includes `repo`, `is:issue`, `is:open`, `label:loom:snag` and `in:title`. Results are merged by issue URL, so at most 80 unique issues enter local scoring; the final displayed top 10 uses the stable local ordering defined below. The API may omit a recent or semantically related issue, so this is explicitly best-effort candidate discovery, not a completeness guarantee. An incomplete query is shown as incomplete and blocks automatic create; the human may retry rather than mistake a partial search for no duplicate.

Title scoring is fixed and uses only Python's standard library:

- Normalize each title with Unicode NFKC followed by `casefold()`. Replace `_` and every Unicode punctuation-category code point with one ASCII space, then collapse and trim whitespace.
- Compute `SequenceMatcher(None, incoming, existing, autojunk=False).ratio()` on the normalized full titles; call it `sequence`.
- Split the normalized titles on whitespace. Retain a token only when it contains at least two Unicode alphanumeric code points. Compute set Jaccard and the shared-token count on those retained tokens.
- When both titles have at least two retained tokens, use those word sets. A non-exact title is eligible only with at least two shared tokens.
- When either title has fewer than two retained tokens—the normal case for CJK or another title written without spaces—remove spaces and non-alphanumeric code points and use sets of adjacent Unicode code-point bigrams instead. A string shorter than two code points contributes its one unigram. A non-exact title is eligible only with at least two shared grams. This is a deterministic fallback, not language-specific segmentation.
- `overlap` is the chosen word- or gram-set Jaccard (`0` when the union is empty). The displayed integer score is `round(100 * (0.70 * sequence + 0.30 * overlap))`. An exact normalized-title match is always a candidate. Any other eligible issue is a candidate only when its score is at least 55.
- Sort candidates by exact normalized-title match first, then descending score, descending `sequence`, descending `overlap`, and finally ascending issue number. Show at most the first 10. No updated-time field participates, so repeated searches over the same issues are stable.

For every candidate the command prints issue number, URL, state, original title, score, `sequence`, word/gram overlap, shared count and the reason it crossed the threshold (`exact title`, `word overlap` or `space-less bigram fallback`). This deliberately prefers explainable false positives over silently missing them: Loom does not claim that string similarity decides semantic equivalence.

When at least one locally scored candidate exists, the command performs zero external writes after the searches and no further ledger transition. The human chooses one of:

```text
./loom snag send SNAG-7 --link <issue-url>
./loom snag send SNAG-7 --create
```

Both follow-up forms are human-gated. `--link` fetches the URL directly and accepts it only when its canonical owner/repository equals the configured target, it is an issue rather than a pull request, it carries `loom:snag`, and it has a supported body marker. It may link an open issue, or a closed issue with exactly one valid structured outcome; a closed issue without an outcome cannot enter the synchronization loop. `--create` explicitly says none of the displayed candidates is the same gap, but is accepted only while the outbox is still prepared; it reruns the exact query before changing the phase to dispatched. With no candidate, the already-authorized original send performs that same first-create path directly.

Search cannot make GitHub's read-then-create sequence atomic. Concurrent processes can both pass the prepared check, but the ledger transition to dispatched serializes the right to issue the request; a stale process must re-read the snag before create. If an external actor nevertheless creates two issues with the same source key, the next exact query returns the conflict and a human resolves it.

All GitHub calls happen outside ledger transactions. The small ledger writes are: prepare the stable outbox; claim the single dispatch; and, after GitHub returns a stable URL or recovery finds it, set `direction=reported`, `issue_url` and `status=sent`. No network call is replayed by a ledger transaction.

## Receiving at the working-state boundary

Any Loom repository may opt into receiving snag issues by declaring its GitHub issue repository and label in core module configuration; this is not game-specific and no repository name is built into the engine. The core setup hook invokes the equivalent of `./loom snag sync --receive` after the ledger is available.

Receive is a bootstrap followed by an incremental watermark; neither path scans all repository issues or all closed snag history.

### Bootstrap

With no stored receiver cursor, `snag sync --receive` calls the repository Issues API with `state=open`, `labels=loom:snag`, `sort=updated`, `direction=asc` and `per_page=100`. It paginates only the current open snag inbox, filtering the `pull_request` field. Before the first request it records GitHub's server time as `started_at`, but it does not persist a cursor yet. All pages are validated in memory, then one ledger transaction creates missing received snags by `issue_url` and stores `receive_watermark=started_at`.

Closed historical issues are intentionally outside bootstrap: they are not actionable intake. An issue open during bootstrap is imported. An issue changed or closed while pagination runs is recovered by the first incremental query because its update is later than `started_at`. The default `max_sync_batch` is 5,000 issues. If the current open backlog exceeds it, bootstrap stops without a ledger write or cursor and reports the count; the operator must reduce the protocol-label backlog or explicitly raise that configured limit. Loom neither silently skips older open work nor weakens Q-7's one-transaction boundary.

### Incremental receive

With a stored watermark `W`, receive queries the repository Issues API with `state=all`, `labels=loom:snag`, `since=W-10 minutes`, `sort=updated`, `direction=asc` and `per_page=100`. The ten-minute overlap covers second-resolution timestamps, page-boundary movement and changes concurrent with the prior run. Results are deduplicated by issue URL and a previously imported URL is updated rather than recreated.

At the start of the run, Loom captures GitHub's server time `S`. It fetches and validates every page returned by that bounded `since` window. One ledger transaction applies all new/changed records and then advances the watermark to `max(W, S)`. If any fetch, validation or ledger write fails, the watermark does not move. A later run repeats the overlap safely. Advancing to the start time rather than the largest returned `updated_at` ensures an empty run still progresses while updates racing after `S` remain eligible next time.

The overlap can return more than one page but not old closed history; normal cost is proportional to recently changed labeled issues. If an outage makes the window exceed `max_sync_batch`, sync stops without advancing the watermark. Raising the limit or reducing erroneous labels lets the same window retry; no partial catch-up can move the cursor past unseen changes.

GitHub Search is not used for the receiver cursor: the Issues API's `since` parameter is the incremental source, and every pull request response is filtered because GitHub's Issues API also returns pull requests.

Each new issue becomes a local open snag with `direction=received`, `issue_url`, the issue title and a snapshot of the handoff body sufficient to triage it. Remote state and outcome remain authoritative on the issue; the local snapshot is the deliverable context on which the repository records its own routing judgment. A human either creates a requirement with `--from SNAG-x`, moving the received snag to `tracking`, or closes local work as duplicate/not-planned through the outcome commands. The inbox separates reported/open, reported/sent, received/open and received/tracking records instead of overloading one message.

The union of local states is:

```text
reported: open -> sending (phase prepared | dispatched) -> sent -> fixed | dropped
received: open -> tracking -> fixed | dropped
```

`tracking` means local work has a requirement chain and prevents an already-routed issue from remaining in the intake inbox. A received duplicate or not-planned decision ends local work as `dropped` while preserving its explicit outcome. A received fixed thread reaches `fixed` only after a release containing its fix has been published.

### Tracked outcomes, reopen and disappearance

Sync fetches comments/outcomes only for new or incrementally changed issues. A downstream project's `sent` snag and a release publisher already know their concrete issue URLs, so they query those URLs directly; neither operation searches closed history. Closing or commenting updates the issue and therefore also appears in the receiver's overlap window.

Reopening changes `updated_at` and is imported on the next incremental run. It clears no local terminal judgment automatically: a received snag already fixed/dropped is flagged `remote_reopened` for a human because reopening cannot revoke a recorded judgment by inference. A tracked URL returning 404 is recorded as `remote_unavailable` and retried directly; deletion and lost permission are indistinguishable, so neither causes fixed or dropped. An unlabeled tracked issue is still followed by its concrete URL, but receive reports the protocol-label drift instead of forgetting it.

## Landing records the fix; release publishes it

Landing and version publication are separate facts. In this repository a requirement lands before `./loom upgrade` cuts its version tag, so landing cannot close the issue while naming a version that does not exist yet.

When a requirement derived from received snags lands, the landing commit receives one trailer per originating thread. A single commit may fix any number of issues, so the trailer is deliberately repeatable:

```text
Loom-Fixes-Snag: https://github.com/owner/repo/issues/18
Loom-Fixes-Snag: https://github.com/owner/repo/issues/27
```

The URL, not the upstream-local or downstream-local `SNAG-x`, is the cross-repository proof. Trailer parsing returns the complete ordered list (deduplicated only by exact URL when acting); it must not load trailers into a one-value dictionary that overwrites repeated `Loom-Fixes-Snag` keys. Each received snag remains `tracking`, now with its fixing requirement/commit recorded.

After a release tag is successfully cut, a non-transactional `released` reconciliation finds every tracked issue whose fixing commit is an ancestor of that tag. A release normally contains many commits, and each commit may carry many snag trailers. Reconciliation therefore builds `(issue_url, fixing_commit, requirement)` records, not a single release-level "fixed issue" field. For each issue URL it posts a separate fixed outcome containing the same release tag and that issue's fixing commit/requirement, closes that issue, then marks only its local received snag fixed in a ledger transaction. The same commit and version may legitimately appear in several issue outcomes, and different commits in one version may close different issues.

If GitHub succeeds for some issues and a later issue or ledger write fails, the next run recognizes each identical per-issue outcome marker and continues the remaining URLs. If the tag exists but GitHub fails, the affected snag remains tracking and the next setup or explicit sync retries. The tag is never rolled back because a notification failed.

Duplicate and not-planned do not wait for a release. Human-gated commands publish their structured outcome and close the issue, then mark the received snag dropped. Repetition is safe because the command first accepts an identical existing marker and rejects a conflicting one.

Why: landing proves which commit addresses the thread; release proves which usable version contains it. Neither fact substitutes for the other.

## Upgrade reconciles the downstream end

After a downstream upgrade has successfully selected and fetched the new engine commit, an `upgraded` reconciliation checks every reported/sent snag:

1. Fetch its issue and structured outcome.
2. Follow duplicate outcomes to the terminal issue, rejecting a cycle, excessive chain, missing issue or conflicting marker.
3. For fixed, resolve the outcome's version and commit from the same engine source.
4. Verify the fixed commit has `Loom-Fixes-Snag: <terminal-issue-url>` and is an ancestor of the commit now locked by the downstream project. An ancestry check, not version-string ordering, proves the fix is in use.
5. Record the fetched outcome URL, terminal issue, version, fix commit and verification result as evidence on the local snag.

This lookup is intentionally issue-first. Each downstream snag starts from its own stored `issue_url`, follows only that issue's duplicate chain, and accepts only the outcome written on the terminal issue it reaches. It never scans a release or commit and guesses which local snag was fixed. Thus one version can fix many projects' issues without ambiguity, while several downstream snags intentionally linked to the same canonical issue all observe the same outcome.

A bare commit lock can still prove ancestry. A project unable to fetch the issue or source keeps the snag sent and reports the exact missing proof; it never degrades a failed verification into trust.

Verified upstream evidence creates a human judgment card rather than closing the snag. The card shows the terminal outcome and the original `@accept`. The human confirms that this project's gap is actually gone; fixed enters local status `fixed`, while a terminal not-planned conclusion can enter `dropped` only by human decision. Mechanical evidence answers "is the upstream fix in the engine I use?"; `@accept` answers "did it solve my project?"

## Retry and transaction rules

Every synchronization follows three rules:

1. Fetch and validate all external input before a ledger transaction.
2. Perform an external side effect before the ledger record that acknowledges it, using stable markers so a retry recognizes success.
3. Never call GitHub from inside a replayable ledger transaction.

Thus receive is all-or-nothing in the ledger, while publication is a small idempotent outbox reconciliation per issue. A missing `gh`, failed authentication or network error is surfaced by setup/release/upgrade with the retry command; no partial input batch is posted and no already-cut release is undone. This is Q-7's decided fetch-then-write boundary made operational.

## Decisions

### Decided: the snag remains the local end (Q-1)

An Agent can record it without external identity or side effect; handing it upstream remains the human's decision.

### Decided: search, then link or explicitly create (Q-2)

The title drops the local ID; exact retry lookup and semantic candidate search run before creation; an existing issue can be linked without spawning another.

### Decided: the conclusion returns through the same issue (Q-3)

Every closure carries fixed, duplicate or not-planned as a structured outcome. Downstream follows duplicate links and verifies a fixed version before local closure.

### Decided: intake is one working-state sync (Q-4)

At setup the receiving repository bootstraps current open labeled issues once, then imports only labeled issues changed since its durable watermark. Tracked outcomes use their concrete URLs; there are no per-issue background pulls or closed-history scans.

### Decided: a human confirms downstream closure against `@accept` (Q-5)

Mechanical verification presents the evidence; it does not close the local snag. A human confirms fixed against the original `@accept`, or decides dropped after a terminal not-planned outcome.

### Decided: a received issue becomes a local open snag (Q-6)

The received/open snag is routed by a human to a requirement or a duplicate/not-planned conclusion. There is no staging kind and intake does not create a requirement before triage.

### Decided: receive fetches completely, then writes once (Q-7)

Receive fetches and validates the complete batch, then creates all missing mirrors in one ledger transaction. Any fetch or validation failure leaves the ledger untouched; rerunning adds only what is new.

## End-to-end example

1. Project A writes `SNAG-7`; a human runs send. Search finds no match, so Issue 18 is created and A records its URL.
2. Upstream setup finds Issue 18 in its open bootstrap or incremental watermark window and creates its own received `SNAG-12` in one ledger write.
3. A human creates `REQ-52 --from SNAG-12`; the snag becomes tracking.
4. REQ-52 lands. Its commit carries `Loom-Fixes-Snag: <Issue 18 URL>`; the issue remains open because no release contains it yet.
5. Release `v0.5.0` is cut on a descendant of that commit. Released reconciliation posts the fixed outcome and closes Issue 18; retry is safe at every boundary.
6. Project A upgrades. Upgraded reconciliation verifies the outcome commit is an ancestor of its locked engine commit and records the evidence.
7. A human runs the original `@accept` judgment. Only then does Project A's `SNAG-7` become fixed.
