---
id: REQ-34
title: A new game repository starts on dev and game-dev, and the scenarios stand on them
status: building
priority:
about: [practice, module, scenario, acceptance]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
depends_on: REQ-33
basis_scenarios: fee1c95b66deb037
basis_design: 1b2a9937bc392b48
---

# REQ-34 A new game repository starts on dev and game-dev, and the scenarios stand on them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the second step split out of REQ-30).

Current state: creating a project without choosing a practice gives it `weave`, including threads, tasks, six roles and a prototype directory. Both acceptance environments (a new game repository and the example project) are also built on `weave` and `branching`, so roughly half the approved scenarios use threads and tasks to test engine behavior.

Wanted: new game repositories enable `dev` and a thin `game-dev` by default, with game repository scaffolding and a project introduction expressed in terms of requirements. They can complete a requirement without threads, tasks, prototypes or playtesting; each project adds its own acceptance checks. Rebuild the two acceptance environments on `dev` and `game-dev`, and rewrite scenarios that use threads to test engine behavior to use requirements while preserving the behaviors they guard. After this step, `weave` and `branching` still exist, but nothing defaults to them and no scenario uses them. Switching the framework repository to `dev` is REQ-36.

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
- 2026-11-17 req33只添加dev那game是怎么做的。为什么还保留了weave的概念，2听你的 (quantuzo)
- 2026-11-17 可以的，改吧 (quantuzo)
- 2026-11-17 这是之前写了错误的设计的AGent对你的设计的评价，你看看，一定要小心不要完全听信它的，他经常容易看似合理的把事情做的不必要的复杂和防守，仅供参考 (quantuzo)
- 2026-11-17 The earlier Results entry 'Prepared unapproved scenario package…' is void: that proposal was withdrawn; the current scenarios are the files listed in the Scenarios section (6ddc80f). Decided by quantuzo.

## Open questions <!-- @questions -->
- [x] Q-1 Should switching this repository to dev (design point 1) be its own requirement? It doesn't depend on the game side, could land sooner, and keeps this requirement's scenario review smaller. → REQ-36

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Starts after REQ-33 has landed and `./loom upgrade` has released a version containing dev. Switching this repository to dev is REQ-36 (REQ-34#Q-1).

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev; a kind of project adds configuration or a module that continues dev, never a second set of work items.** This step makes game repositories, and the acceptance built on them, stand on it.

1. **A new game repository is dev plus a thin `game-dev`.** `loom init` defaults to game-dev, whose scaffold enables dev with it; game-dev brings game scaffolding and the introduction, and declares no work item, gate or role. The game project's acceptance is its own `verify`. Why: making a game is the same collaboration; what is specifically game work is optional capabilities (REQ-35).
2. **A practice is chosen once, explicitly, at init.** `--practice` names what the project is; the modules it needs come from its scaffold, and a practice whose required modules can't be enabled is refused before anything is created. No detection from source files, no profile command.
3. **The example project is rewritten as requirements**, with content that a check on empty data can't pass. No old IDs (loom-dev.from-scratch).
4. **Acceptance stands on what projects actually use.** Every approved scenario keeps its guarantee and its negative cases; only the vocabulary moves. A scenario that used threads or tasks merely as some work item now uses requirements; one that proves the engine is practice-neutral keeps its own custom practice and stops leaning on weave; one-task-one-commit and order-then-start, which tested only branching, retire: their guarantees already hold on requirements in done-one-commit and order-workspace. No scenario depends on weave or branching afterwards. Why: a rewrite that weakens an assertion silently loses acceptance a human approved.
5. **Optional game capabilities wait for REQ-35.** asset-pipeline, perf-budget, playtest-kit and release-assets still require weave, so a new game repository starts without them; no game project exists yet, so nothing is lost. weave and branching stay in `modules/` until REQ-35 only because of them: nothing defaults to them and no scenario uses them.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written from the approved plan, one file per planned item; awaiting approval of the files. They sit in scenarios/todo/; a revised file replaces the approved scenario of the same name when it lands. The example project is a contract the files state: REQ-1 done with both judgments, REQ-2 wanted with design and scenarios written and neither judged, REQ-3 wanted with nobody on it, REQ-4 dropped by a human.

New:
- game-starts-on-dev.py: `loom init` (default and `--practice game-dev`) gives core, dev and game-dev, game scaffolding (game/, assets/, project/vision.md, no prototypes/) and a README in terms of requirements; kinds, gates and roles are exactly a dev-only project's; a requirement lands as one commit on main with no thread, task, prototype or playtest, refused while the project's own `verify` fails.
- practice-refused-before-creating.py: a practice requiring a module that can't be enabled, or an unknown practice, is refused naming it and leaves no directory behind; the same practice requiring dev, which its scaffold enables, is created.

Runner:
- run: the example repository is modules/game-dev/examples on dev + game-dev (its requirements moved into the ledger); the game repository stays a plain `loom init`, so it follows the new default.

Moved from threads/tasks to requirements, guarantee and negative cases unchanged (before → after):
- by-hand.py: THREAD-2 finalization approved on the page → REQ-2's design confirmed on the page; recorded by hand, only the scenarios card still waits.
- said-in-chat.py: THREAD-2 → production by proxy → REQ-2 both judgments + building by proxy, never "by hand".
- judgment-binds-version.py: spec edited after approval → design edited after both judgments: the design card is back and building is refused.
- judgment-self-sufficient.py: card basis shows AC-1 → the design card's basis shows the design text.
- checkpoint-matches-source-session.py, checkpoint-reads-only.py: `fr` on THREAD-1/2 → `said` on REQ-3/REQ-2.
- posting-source-metadata.py: `fr` on THREAD-1 → `said` on REQ-2.
- defect-any-practice.py: violates an unapproved THREAD-2 refused / finalized THREAD-1 posted → violates REQ-2 (nobody judged) refused / REQ-1 (confirmed, done) posted.
- extends-adds-conditions.py: thread needs sound_by to enter review → requirement needs sound_by to enter building.
- order-complete.py: TASK-4 order as implementer, context has AC-, writable names TASK-4, owner shown in `next production` → REQ-3 order as developer, context has its Wanted text, where it may write is the workspace named for REQ-3 (dev declares no writable paths; `writable` is still present), owner shown on the board.
- stale-order-rejected.py: TASK-4 implementer takeover → REQ-3 developer takeover.
- run-is-retired.py: TASK-4 implement / reject in review / fix / pass → REQ-3 developed, landing refused by the project's verify, fixed, landed done (dev has no reviewer, so the send-back is the refused landing); no ./loom run, launch settings start nothing; `next human` lists REQ-2 and an open question instead of matching the word "human".
- page-work-record.py: a task's approach → a requirement's thought: absent from the ledger copy, present in export.
- page-data-is-cli-data.py: /doc/THREAD-2 → /doc/REQ-2.
- snapshot-edits-stopped.py, reminder-when-named.py, priority-by-human.py, find-by-concept.py: threads → requirements (`next ideation` → `next dev`, .ledger/pipeline/threads → .ledger/requirements).
- init-with-practice.py: default is dev + game-dev and AGENTS.md speaks of requirements; the custom practice still gets none of it.
- example-checks-clean.py: 7 weave deliverables → the 4 requirements above, each in its state, file tiers 5/4/4/6, 0 errors.

Practice-neutral, kept on their own custom practices and made self-sufficient:
- claim-moves-when-declared.py: weave task todo → doing → a project extension's chore declared open → doing.
- terminal-statuses-sink.py: weave build triaged (tier 5) / task cancelled (tier 6) → a project extension's piece printed (tier 5) / spiked (tier 6), still not the words done/dropped.
- extends-only-adds.py: extends weave's task → extends a chore kind its own extension declares (dev's requirement already merges).
- module-answers-by-code.py, no-loose-ends.py: declare their own production loop (and implementer role) instead of borrowing weave's.
- practice-swapped.py: what must vanish after swapping is dev's vocabulary (requirement, REQ, the two gates) instead of weave's.

In the planned list but unchanged, since they use no thread or task: replay-preserves-posting-source, history-keeps-posting-sessions, order-source-is-initial (framework fixture; "THREAD" there is only CODEX_THREAD_ID), page-offline, page-knows-engine-words-only.

Retired (quantuzo agreed in Said, 2026-11-17): one-task-one-commit (covered by done-one-commit, blame included) and order-then-start (covered by order-workspace); deleted when this lands.

