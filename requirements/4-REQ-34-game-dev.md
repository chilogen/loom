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

Wanted: new game repositories enable `dev` and a thin `game-dev` by default, with game repository scaffolding and a project introduction expressed in terms of requirements. They can complete a requirement without threads, tasks, prototypes or playtesting; each project adds its own acceptance checks. Rebuild the two acceptance environments on `dev` and `game-dev`, and rewrite scenarios that use threads to test engine behavior to use requirements while preserving the behaviors they guard. After this step, `weave` and `branching` still exist and can be enabled, but are no longer the defaults or the foundation for scenarios.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on REQ-30's direction and the 2026-11-17 scenario review. Proposed revision; neither this refinement request nor the review constitutes design confirmation or scenario approval. Depends on REQ-33.

### Choosing the project configuration through the existing CLI

`loom init my-game` defaults to game-dev; explicit `loom init my-game --practice game-dev` produces the same configuration with core, dev and game-dev. Initialization must install/enable dev before or together with game-dev, producing a valid modules list in one invocation. Merely declaring requires = ["dev"] is insufficient with today's CLI; do not leave the new project with a missing dependency. Keep this change limited to the required initialization behavior rather than silently redesigning dependency resolution for every command.

`loom init my-tool --practice dev` produces core + dev without game scaffolding. Existing framework checkouts use dev in loom.toml and local project/extensions/loom-dev. Existing custom --practice <module-or-directory> behavior remains available and need not use dev. Choice is explicit configuration, never automatic source-type detection. Daily development commands are shared across configurations. No profile command, profile inheritance hierarchy or repeated per-task profile selection is introduced. Document that loom-dev is for developing Loom itself, not every project that uses Loom.

### Thin game-dev and its example

Upstream game-dev depends on dev and contributes game scaffolding, a requirement-based introduction and example data. It declares no kinds, gates or roles. It does not automatically require prototype, builds, playtesting or a Unity toolchain. Game acceptance is chosen by the project; project checks can refuse completion without using Loom's own scenarios/run. This step does not implement Unity compilation.

Rewrite example data directly in terms of requirements; no retained old thread/task identifiers or user-project migration. Provide explicit nonempty example contents, known counts and useful judged/unjudged states so example validation and page tests cannot pass on empty data. A successful check alone does not prove acceptance happened.

### Scenario environments and the transition

scenarios/run's default GAME and EXAMPLE move to dev + game-dev. Adapt lib.py with explicit helpers for setting up a requirement with the required basis/gates and for executing in its returned workspace. Avoid global implicit chdir assumptions or hiding failed operations.

Until REQ-35 retires approved old-practice behavior, the remaining legacy-only scenarios explicitly construct isolated weave/branching fixtures. Keep those fixtures separate from the default new-project path. This is temporary acceptance setup, not product compatibility/migration. REQ-34 must pass the complete active suite without prematurely deleting old scenarios.

### Preserve the assertion, not just the vocabulary

Use requirements for engine tests where equivalent. Retain custom-practice fixtures where they prove the engine is generic. In particular keep CHORE/newspaper tests, use uncommon terminal status names, and explicitly test claim declarations that do advance status. Do not replace these with dev defaults, which would stop testing those capabilities.

For two-gate requirements identify judgment cards by (deliverable ID, gate ID), not first-card position or ID absence. Satisfy unrelated entry conditions before exercising an added condition and check the actual refusal reason. Store source/session probes as ledger entries (for example said), not branch-only work records. Keep order role/context/model/token/writable coverage and use order.workspace. For merge-extension conflict tests use a kind without a pre-existing merge declaration, preserving both the named conflict and the single-extension success.

The scenario-by-scenario plan lives in Scenarios below. Scenario summaries may update old example vocabulary, but their underlying guarantees and negative cases stay intact. No approved scripts are changed merely by approving the overall architecture; prepare concrete proposed edits for human scenario approval. Any actual behavioral change or additional missing coverage is identified separately.

### Boundaries

Do not delete weave/branching or reorganize prototype/playtest/assets/performance here. Preserve REQ-5's run-is-retired guarantees on the new foundation; it is not an obsolete driver scenario to delete. REQ-35 owns retirement of the temporary legacy fixtures alongside the old practice after its replacements are accepted.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not yet approved. New scenarios are on branch `REQ-34-game-dev`:

- scenarios/todo/dev-same-in-framework-and-game.py: a new game repository and the framework repository complete work using the same commands; both enable the same dev, pass both gates and land one commit; the game repository has no threads or tasks
- scenarios/todo/game-starts-thin.py: a new game repository includes only dev and game-dev, and game-dev declares no kinds; it has scaffolding and an introduction expressed in terms of requirements, and can complete a requirement without prototypes, builds or playtesting
- scenarios/todo/game-acceptance-is-the-projects-own.py: acceptance in a game repository belongs to the project; a failing check added by a project extension prevents completion, and a passing one allows it, without involving scenarios/run

Approved scenarios requiring changes (preliminary list based on file headers and vocabulary, not yet read individually; complete the changes for each before approval; human authorization required):

- Acceptance environments themselves: scenarios/run, scenarios/lib.py
- New project defaults: init-with-practice, fresh-game, example-checks-clean, practice-swapped
- Engine behavior tested using threads, tasks or the example project; change vocabulary while preserving behavior: by-hand, said-in-chat, judgment-binds-version, judgment-self-sufficient, priority-by-human, find-by-concept, no-loose-ends, terminal-statuses-sink, claim-moves-when-declared, stale-order-rejected, order-complete, defect-any-practice, extends-adds-conditions, extends-only-adds, module-answers-by-code, checkpoint-reads-only, checkpoint-matches-source-session, posting-source-metadata, snapshot-edits-stopped, reminder-when-named, page-knows-engine-words-only, page-work-record, page-offline, page-data-is-cli-data

