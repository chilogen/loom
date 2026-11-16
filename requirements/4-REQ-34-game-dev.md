---
id: REQ-34
title: A new game repository starts on dev and game-dev, and the scenarios stand on them
status: wanted
priority:
about: [practice, module, scenario, acceptance]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: REQ-33
---

# REQ-34 A new game repository starts on dev and game-dev, and the scenarios stand on them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the second step split out of REQ-30).

Current state: creating a project without choosing a practice gives it `weave`, including threads, tasks, six roles and a prototype directory. Both acceptance environments (a new game repository and the example project) are also built on `weave` and `branching`, so roughly half the approved scenarios use threads and tasks to test engine behavior.

Wanted: new game repositories enable `dev` and a thin `game-dev` by default, with game repository scaffolding and a project introduction expressed in terms of requirements. They can complete a requirement without threads, tasks, prototypes or playtesting; each project adds its own acceptance checks. Rebuild the two acceptance environments on `dev` and `game-dev`, and rewrite scenarios that use threads to test engine behavior to use requirements while preserving the behaviors they guard. The framework repository itself switches from declaring the requirement in `loom-dev` to the upstream `dev` released by REQ-33, keeping only framework-specific development concerns in `loom-dev`. After this step, `weave` and `branching` still exist and can be enabled, but are no longer the defaults or the foundation for scenarios.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 我怎么确认一个项目应该用dev+loom_dev还是 dev+game_dev  loom_dev和game_dev相当于一个子profile吧 你帮我审查REQ-34中会修改的已有验收场景，前后会是怎样 (quantuzo)
- 2026-11-17 你还没有回答实际开发中，项目怎么决定自己是走dev+loom_dev还会四dev+game_dev，是不同的cli命令吗 (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)
- 2026-11-17 并进 REQ-34 (quantuzo)
- 2026-11-17 好的，废弃需求30,然后你可以执行剩余三个需求的场景编写吗，这是合理的吗 (quantuzo)
- 2026-11-17 结合当前实际实现，评审一下啊REQ-33 34 35的设计，你看看还有什么不合理或者是不周到的地方吗 (quantuzo)
- 2026-11-17 这几个需求的设计和场景设计都很有问题，你重新做吧 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on REQ-30's direction and the 2026-11-17 scenario review. Proposed revision; neither this refinement request nor the review constitutes design confirmation or scenario approval. Depends on REQ-33.

### Choosing the project configuration through the existing CLI

`loom init my-game` defaults to game-dev; explicit `loom init my-game --practice game-dev` produces the same configuration with core, dev and game-dev. This needs no new dependency mechanism: init already takes the module list from the practice's scaffold loom.toml (weave does this today), so game-dev's scaffold lists dev and game-dev; only the --practice default changes. A practice given as a module directory that requires a module its project does not enable is refused at init with a message naming the missing module, not left as a broken project. Dependency resolution for other commands stays as it is.

`loom init my-tool --practice dev` produces core + dev without game scaffolding. Existing custom --practice <module-or-directory> behavior remains available and need not use dev. Choice is explicit configuration, never automatic source-type detection. Daily development commands are shared across configurations. No profile command, profile inheritance hierarchy or repeated per-task profile selection is introduced. Document that loom-dev is for developing Loom itself, not every project that uses Loom.

### This repository switches to dev

REQ-33 lands and ./loom upgrade releases a version containing dev before this starts, so this requirement's workspace can enable it. This repository's loom.toml enables dev and sets dev's verify to scenarios/run; loom-dev declares no kinds, keeps the framework-only conventions listed in REQ-33 "What remains framework-only", and adds its framework instructions to dev's developer role by the role continuation REQ-33 adds. Requirements already dropped carry decided_by (REQ-13 and REQ-15 were filled by quantuzo on 2026-11-17). The framework scenario fixture copies this workspace's source, so approved scenarios and scenarios/lib.py that depend on loom-dev declaring the requirement or its settings are adapted here, under scenario approval.

### Thin game-dev and its example

Upstream game-dev depends on dev and contributes game scaffolding, a requirement-based introduction and example data. It declares no kinds, gates or roles. It does not automatically require prototype, builds, playtesting or a Unity toolchain. Game acceptance is chosen by the project; project checks can refuse completion without using Loom's own scenarios/run. This step does not implement Unity compilation.

Rewrite example data directly in terms of requirements; no retained old thread/task identifiers or user-project migration. Provide explicit nonempty example contents, known counts and useful judged/unjudged states so example validation and page tests cannot pass on empty data. A successful check alone does not prove acceptance happened.

### Scenario environments and the transition

scenarios/run's default GAME and EXAMPLE move to dev + game-dev. Adapt lib.py with explicit helpers for setting up a requirement with the required basis/gates and for executing in its returned workspace. Avoid global implicit chdir assumptions or hiding failed operations.

Until REQ-35 retires approved old-practice behavior, the remaining legacy-only scenarios explicitly construct isolated weave/branching fixtures. Keep those fixtures separate from the default new-project path. This is temporary acceptance setup, not product compatibility/migration. REQ-34 must pass the complete active suite without prematurely deleting old scenarios.

### Preserve the assertion, not just the vocabulary

Use requirements for engine tests where equivalent. Retain custom-practice fixtures where they prove the engine is generic. In particular keep CHORE/newspaper tests, use uncommon terminal status names, and explicitly test claim declarations that do advance status. Do not replace these with dev defaults, which would stop testing those capabilities.

For two-gate requirements identify judgment cards by (deliverable ID, gate ID), not first-card position or ID absence. Satisfy unrelated entry conditions before exercising an added condition and check the actual refusal reason. Store source/session probes as ledger entries (for example said), not branch-only work records. Keep order role/context/model/token coverage and use order.workspace; for requirements the returned workspace is the writable scope (REQ-33), so writable assertions become workspace assertions. For merge-extension conflict tests use a kind without a pre-existing merge declaration, preserving both the named conflict and the single-extension success.

The scenario-by-scenario plan lives in Scenarios below. Scenario summaries may update old example vocabulary, but their underlying guarantees and negative cases stay intact. No approved scripts are changed merely by approving the overall architecture; prepare concrete proposed edits for human scenario approval. Any actual behavioral change or additional missing coverage is identified separately.

### Boundaries

Do not delete weave/branching or reorganize prototype/playtest/assets/performance here. Preserve REQ-5's run-is-retired guarantees on the new foundation; it is not an obsolete driver scenario to delete. REQ-35 owns retirement of the temporary legacy fixtures alongside the old practice after its replacements are accepted.

### Concrete scenario review package

The 29 before/after decisions are now implemented as proposed copies in scenarios/todo/req34/ and the review patch listed in Scenarios. Existing active scripts remain unchanged pending approval. The exact example has three declared IDs/states; custom CHORE modules explicitly declare their own production loop and role so they do not accidentally depend on weave.

### Existing scenario review: before -> after; guarantees to preserve

1. init-with-practice: default weave/thread/game scaffold -> default dev+game-dev/requirement/game scaffold; keep custom newspaper selection, no game leakage and custom PIECE creation.
2. fresh-game: fresh game/example check clean and sync current -> same assertions on new environments; no intrinsic script rewrite needed.
3. example-checks-clean: seven valid old example deliverables -> an explicitly enumerated, nonempty valid new example with an exact expected count. Never reduce this to "0 errors" on an empty example.
4. practice-swapped: core-only then custom newspaper lifecycle -> retain the custom workflow, all module-independence checks, dependency refusal, routing, human gate and role behavior. Do not replace PIECE with REQ.
5. by-hand: page approves thread finalization -> page approves the identified requirement gate; preserve field updates, by-hand provenance and disappearance of that specific card.
6. said-in-chat: order posts thread approval for a human -> requirement/developer equivalent; preserve by-proxy provenance and absence of by-hand. Identify the specific gate.
7. judgment-binds-version: edit approved thread basis -> edit an approved requirement gate basis; preserve invalidation, reappearing card and blocked advancement/held behavior. Do not confuse a still-pending second gate with invalidation.
8. judgment-self-sufficient: first thread card has its basis and consequences -> locate requirement card by ID+gate; require the actual basis text and consequences, not an empty card or arbitrary first card.
9. priority-by-human: thread ideation ordering -> requirement dev ordering; retain refusal of agent-set/invalid priority, human-set ordering, filename tiers and actor history.
10. find-by-concept: thread about queries -> requirement about queries; preserve related/unrelated/absent concepts, counts, create-time related-item hints and subsequent updates.
11. no-loose-ends: custom CHORE unresolved/resolved/routed entries -> keep CHORE and all completion/drop refusal and success assertions; no intrinsic conversion required.
12. terminal-statuses-sink: BUILD triaged and TASK cancelled -> custom module with uncommon first/later terminal names. Preserve tiers 5/6 without only using done/dropped. Existing summary also promises wrong-tier detection but script lacks that case: propose it explicitly as additional coverage, not silently claim it already exists.
13. claim-moves-when-declared: weave TASK todo -> doing on claim -> custom kind explicitly declaring claim.to. Preserve owner and actual status advance; dev's non-advancing claim is not an equivalent substitute.
14. stale-order-rejected: task takeover rejects old token and accepts new -> requirement workspace takeover, ledger/work entries chosen explicitly; retain both refusal and success.
15. order-complete: task role/context/AC/writable/model/token/posting/todo -> equivalent meaningful requirement basis, scope, model, token, posting and ownership checks, using returned workspace. Do not drop writable assertions because branching no longer supplies them.
16. defect-any-practice: refuse unjudged thread pointer, accept judged pointer and refuse missing pointer -> unjudged/judged requirement equivalents in a game project; retain all negative cases.
17. extends-adds-conditions: thread review requires sound_by -> requirement building gains a required field. Meet design/acceptance prerequisites first, assert refusal specifically cites the added field, then success.
18. extends-only-adds: alpha/beta merge conflict naming both, one extension works, structural edit/unknown status refused -> custom kind without an existing merge. Direct conversion to dev requirement would fail on dev/alpha before testing alpha/beta.
19. module-answers-by-code: custom CHORE next/entry/creation/context/check hooks -> retain the custom kind and all five public hook checks. Supply its own role if the old implementer role disappears; no requirement conversion needed.
20. checkpoint-reads-only: thread FR ledger writes by two sessions -> requirement ledger writes (such as said); retain unchanged ledger ref, repeatability, session exclusion, fresh session and author fallback, and reconciliation guidance.
21. checkpoint-matches-source-session: same session ID across Claude/Codex -> same cases on requirement ledger writes; retain harness separation, explicit-session fallback, no-session fallback and no writes.
22. posting-source-metadata: source combinations on thread FR writes -> requirement ledger writes; preserve every explicit/unknown/ambiguous/custom/fallback combination and trailers. Do not use branch-only thought records.
23. snapshot-edits-stopped: thread snapshot file -> actual requirement snapshot path; retain body/status/full-write/new-file denial plus ordinary-file allowance. Test hook events, not destructive operations.
24. reminder-when-named: existing THREAD triggers reminder -> existing REQ triggers reminder; retain ordinary chat, unrelated ID-shaped words and nonexistent work-item negative cases.
25. page-knows-engine-words-only: vocabulary from old game environments -> new schema plus a custom practice vocabulary sample; preserve no hardcoded module kinds/prefixes/gates in static page files. Two dev-only schemas are not diverse evidence.
26. page-work-record: TASK approach/evidence absent from ledger but exported -> REQ thought/change/result in returned workspace; preserve no work sections/content in ledger and actual content in export.
27. page-offline: locally served HTML and referenced assets, no external loads -> same assertions; no intrinsic script rewrite needed.
28. page-data-is-cli-data: pending thread card and /doc/THREAD-2 -> nonempty, explicitly identified pending requirement card and its document; retain judgments/schema/doc equality, board contents and unknown-ID 404 with reason. Equal empty cards/boards are insufficient.
29. run-is-retired (added by REQ-5; omitted from the earlier list): preserve absent run command, inert old launch settings/environment, direct orders through rejection/fix/resubmission/done, human waiting information and surviving scenarios/run. Use an explicit custom review fixture where needed; do not silently remove the review cycle or the non-gate human waiting assertion because dev does not provide old task states.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not approved. Concrete package: scenarios/todo/REQ-34-review.md on branch REQ-34-game-dev, workspace ../loom_worktree/REQ-34.

New proposal files:

- scenarios/todo/dev-same-in-framework-and-game.py
- scenarios/todo/game-starts-thin.py
- scenarios/todo/game-acceptance-is-the-projects-own.py
- scenarios/todo/init-selects-project-composition.py (default/explicit game-dev plus dev-only initialization; one command enables a valid dependency set)

scenarios/todo/req34/ contains concrete proposed copies of all 29 previously reviewed existing scenarios, a workspace-aware helper, proposed runner and exact new example data. scenarios/todo/REQ-34-existing-scenarios.patch packages those changes for human review and application after approval. The existing approved scripts and active runner are untouched. Proposed changed versions have blank approval headers.

The example is explicitly three items: REQ-1 wanted dash, REQ-2 wanted parry, REQ-3 human-dropped retired idea. Manifest, count and individual-ID checks prevent success on empty data. Tests establish their own approvals. The runner supplies explicit weave/branching fixtures only for one-task-one-commit and order-then-start until REQ-35 retirement.

The detailed 29-item before/after review remains in Design. The copies preserve custom newspaper/CHORE tests, advancing claims, uncommon terminal names, alpha/beta merge conflicts and specific refusals, independent judgment-card identity, source/session metadata on ledger entries, declared order scope, page neutrality and no-run direct-order review/resubmission. Added wrong-tier detection is marked as new coverage. No existing behavior is retired by this package.

All 33 scenario proposals were run exclusively through scenarios/run. Baseline: 10 generic/preserved cases pass; 23 fail on the old default modules, absent dev/game-dev and absent new example requirements/data. The new-practice paths require REQ-33/34 implementation and the proposed harness; current failures are not acceptance. Subsequent paths behind missing dependencies cannot yet be runtime-validated. See scenarios/todo/REQ-34-validation.txt. Python syntax and complete patch applicability were checked.

Human design confirmation and scenario approval remain pending, including the concrete old-scenario rewrites and explicitly added coverage. Full active-suite passing remains required for done.

