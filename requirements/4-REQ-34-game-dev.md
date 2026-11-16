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
Based on the confirmed design of REQ-30, this requirement implements two sections: "Project workflows extend work items rather than introduce another set" (the `game-dev` part) and "No migration".

### `game-dev` contains only scaffolding and an introduction

It declares no kinds, gates or roles and depends on `dev`. Move scaffolding and the example project from `weave` and rewrite them in terms of requirements. Rewrite example data directly without retaining old IDs.

### Change the foundation of scenarios, preserving the behavior they guard

The new game repository created by `scenarios/run` uses the new defaults; the example project uses the `game-dev` example. Scenarios using threads and tasks to test engine behavior switch to requirements and their statuses and gates. Each scenario's opening statement of what it guards stays unchanged; any change must be identified separately for human judgment.

Why do this now rather than during retirement: first move all scenarios off the old practice and get them passing. Removing the old practice then causes no scenario failures, leaving only deletion and reorganization for that step.

### Scope of this step

Do not delete `weave` or `branching`, or reorganize prototype, playtest, asset or performance modules. Scenarios that test only the old practice's own behavior (merging tasks into threads, `start` creating workspaces, driver dispatch) stay unchanged in this step and belong to REQ-35.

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

