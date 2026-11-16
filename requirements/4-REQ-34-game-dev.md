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

## Open questions <!-- @questions -->

## Design <!-- @design -->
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

