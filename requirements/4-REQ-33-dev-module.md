---
id: REQ-33
title: A shared dev module declares the requirement, and the framework repository uses it
status: wanted
priority:
about: [practice, module, requirement]
owner:
design_by:
scenarios_by:
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-17
---

# REQ-33 A shared dev module declares the requirement, and the framework repository uses it

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-16 (the first step split out of REQ-30).

Current state: the requirement work item is declared in the framework repository's own project extension, `loom-dev`, and is unavailable to other projects. Game projects have a separate set of threads and tasks.

Wanted: an upstream module, `dev`, declares requirements and can be enabled by any project. The framework repository switches to it, keeping only framework-specific development concerns in its own extension. A project enabling only `dev` can take work from wanted to done using the same commands. Dropping a requirement records who decided. This step leaves the game side unchanged: `weave`, `branching` and the defaults for new game projects stay as they are.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 那拆3个需求和场景吧，但是之前这些场景是不是都得改一遍，这件事在哪干 (quantuzo)
- 2026-11-17 详细解释一下REQ-33中放入dev和留在loom-dev的部分 (quantuzo)
- 2026-11-17 结合我们刚刚的聊天，你更新一下这几个需求的设计，然后回报当前状态是否还有需要我决定的内容 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Based on REQ-30's overall direction. This revision is a proposal for human confirmation, not an approval inferred from the discussion.

### Landing order: ship dev first, switch this repository after the upgrade

The engine and upstream modules come from the version tag the lock points to, while project extensions are read from the workspace. So this repository cannot stop declaring the requirement in loom-dev and enable dev in the same commit that adds dev: until a tag contains dev, ./loom there refuses to start (nonexistent module), and dev and loom-dev cannot both declare the requirement (kind conflict). This requirement therefore only adds upstream dev and its acceptance; this repository keeps using loom-dev unchanged until it lands and ./loom upgrade cuts a version containing dev.

Switching this repository to dev (loom.toml, loom-dev declaring no kinds, backfilling decided_by on requirements already dropped, adapting approved scenarios and scenarios/lib.py that depend on loom-dev declaring the requirement or its settings) is the next step. It changes approved acceptance, so it is carried by its own requirement, not done as a small fix.

### Shared dev: the development contract

Create upstream module `dev`, usable by a software project without any game or framework-specific module. It declares requirement (`REQ`) states wanted/building/done/dropped, claims from wanted and building without changing status, requirement templates, default developer role, human to-dos and developer inboxes, and the design and acceptance gates. Both gates must pass before building; each binds to its own section so changing one basis expires only that judgment. Dropping a requirement requires the human decision and `decided_by`.

The template keeps exactly today's sections and anchors: ./loom check requires every template section in every existing requirement, so a new section would make all existing requirements invalid. Keep anchors/fields `scenarios` and `scenarios_by` for existing callers. In shared guidance they mean the project's approved acceptance criteria, not necessarily Python scripts. A template must not tell every project to create scenarios/todo/ or run scenarios/run.

Acceptance at done is dev's general mechanism: dev carries today's verify hook and its `verify` setting, empty by default. When set, requirement done and defect fixed run that command, refuse on failure, and on success the program records the evidence in Results. Each project's acceptance is a setting, not its own hook.

Shared records include said, questions and their resolutions, thoughts, changes, results and left-undone entries. Preserve their storage contract: shared decisions and requirement basis are ledger content; thought/change/result/left work entries travel on the executor's branch in records/<ID>.md. Preserve routing of unresolved work, and the rule that completion cannot silently discard it.

The default developer role explains requirement refinement, waiting for both human approvals before implementation, executing the project's acceptance, recording evidence and handling loose ends. Remove framework-only Python, runner and source instructions from the shared role. Orders must still provide usable role/context/model/token and the returned workspace, without relying on branching's TASK-specific scope.

### Core defects and engine responsibilities stay where they are

Core continues to declare FIX, violates/repro/caused_by/Guard requirements and their generic checks. dev extends core defects with landing behavior and retains the reusable defect work-record entries. dev declares requirement done -> main and defect fixed -> main. It does not execute Git branch/worktree/rebase/merge operations. The engine prepares and returns the workspace and performs landing; callers continue there. Taking an order is claiming, not human approval.

### What remains framework-only (applied in the switching step)

After the switch, loom-dev declares no kinds of its own. It retains executable Python scenario conventions (standard library, scenarios/lib.py, headers and human approval, todo-to-active movement, run exclusively via scenarios/run), the FIX guarding-scenario approval gate, verify = "scenarios/run", engine source/layering/delivery rules and release checks. Enabling dev alone does not impose Loom's Python harness, regression-scenario approval policy, source layout or engine release procedure; enabling both preserves all of those protections in this repository. This requirement must keep that split possible but does not perform it.

### Project selection and scope

After this step, `loom init my-tool --practice dev` creates a dev-only software project. The project reads committed configuration; it does not infer a profile from source files, and daily new/order/write/set commands stay the same. dev is not mandatory for custom non-development practices such as the newspaper test module.

This step does not change this repository's configuration, introduce game-dev, change the default game practice, retire weave/branching, or rewrite game-based engine scenarios. Approved scenarios stay unchanged. Dependency resolution and game initialization belong to REQ-34.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Proposed, not yet approved. New scenarios are on branch `REQ-33-dev-module`:

- scenarios/todo/dev-shared-by-any-project.py: upstream module dev declares requirements; the framework repository's extension no longer declares any kinds; a project enabling only dev and the framework repository complete work using the same commands
- scenarios/todo/dropped-requirement-says-who.py: dropping a requirement records which human decided; an Agent cannot fill in the name on its own

Approved scenarios requiring changes (human authorization required):

- scenarios/dropped-branch-archived.py: supply decided_by when dropping; the guarded behavior stays unchanged
- scenarios/supersede-when-newer-done.py (REQ-32, now implemented): the same change

Preparation required before scenario approval (no approved scenario files changed by this refinement):

- Update the new proposal scripts to continue in order.workspace, not assume order switches the caller. All commands and work-record writes use that workspace; inspect completion from a surviving checkout where appropriate.
- Cover dev-only initialization and guidance: no mandatory Python/scenarios/run, usable generic role and writable scope, with the full framework-specific instructions and acceptance still supplied when loom-dev is present.
- Verify the two gate bases independently and that the framework's full acceptance and FIX guard gate are preserved. Reuse existing approved coverage where sufficient; list any required edits explicitly before approval.

