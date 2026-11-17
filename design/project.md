# One ledger, each with its own practice

Status: confirmed by a human (quantuzo, 2026-11-12).

## Essence

A Loom project consists of three things: one locked engine version, one practice, and the project's own content. There's only the one ledger in the engine; projects differ only in their practice, and a practice is a module the project enables. The framework repository is such a project, whose content happens to be Loom's source.

Developing Loom and developing games with Loom are currently done two ways, because this sentence fails in two places. core is always enabled yet holds the game-making practice, so projects that don't make games can't use Loom. The engine lives in the project: a game repository has a copy, and the framework repository has the source being changed, with no version of the engine separate from the source, so hand-maintained files stand in for the ledger. The first two principles below each fix one place; the last two follow from the fixes.

This design is about what a project consists of. How the engine itself is laid out is in `design/engine-words.md`, and how posting works is in `design/posting.md`.

## Principles

### core is the ledger's module; the practice is a module the project enables

core keeps only what still holds when the practice is swapped: the rules for posting (deliverables go through `./loom`, gate fields belong to humans, generated files aren't edited by hand), adapters, the entry guide, how to write extensions, snags — the engine missing a piece happens under any practice — and defects — code not doing what a human already judged it should happens under any practice. The requirement, its two gates and its role are one practice module, dev, enabled by the project like any other module; the game repository scaffold continues it (game-dev), and game capabilities (prototypes, playtests, assets, performance) are optional modules attached to it.

The test is the same one the engine uses: does it still hold with another practice? What holds belongs to core; what doesn't belongs to the practice.

The ledger's own config (how long until a claim counts as interrupted, the line budget of files read every time) is engine settings, overridden by project config; the engine no longer reads core by name. What scaffold a new project gets, and how `AGENTS.md` introduces the project, is given by the practice; a module that continues it adds its own introduction after the practice's, as roles and the entry guide continue by name.

Why: `design/engine-words.md` makes the engine not know practice words, but "the module that's always enabled" still holds a practice, which amounts to every project being given a default practice. The engine reading core's config by name is core's last remaining private channel.

### The engine doesn't live in the project; the project only records which version it uses

A project's repository has only a one-line lock: where the engine comes from and which commit. The engine itself lives outside the project; each machine fetches it by the lock once, one copy per commit per machine, discardable and refetchable at any time. `./loom` always runs the version the lock points to. Changing the lock is upgrading, a thing with a basis, posted.

Game repositories and the framework repository don't differ on this. The framework repository's lock points to one of its own commits, moving only to commits that landed, which passed all scenarios when they landed; the engine, core and modules at the repository root are this project's product, and changing them is the same as changing game code in a game repository. Scenarios still accept the product: running the workspace source in a freshly generated repository, regardless of the version the lock points to.

Why: which engine version posted is a fact and belongs in git; the engine's content can be computed from the lock, and what can be computed isn't written. With a copy written into the repository, game repositories need three rules to stop Agents reading and changing it, and the framework repository has two copies of the source; with the engine outside the project, those paths don't exist and need no blocking. The engine being changed also runs its own development flow: a half-changed engine's postings can't be trusted, and breaking it would block itself; once product and tool are separate, a breakage only affects the product, the scenarios catch it, and the tool changes only at a moment humans know about.

### The framework development practice is the framework repository's own extension

The framework development practice restated in ledger words, bringing no new concepts:

- Requirements are deliverables declared by this practice. Wanted, building and done are its statuses.
- A human confirming the design and approving the scenarios are two gates guarding wanted → building, with the original text of the design draft and scenarios as the basis; a judgment only holds for the version seen at the time, and if the draft changes it must be confirmed again. Entering building checks only the two gates; who is on it isn't a gate.
- Starting is claiming. The claim is in the ledger, and all branches see the same copy. Claiming only records who, in wanted or building; it doesn't move status. Writing a requirement's content before building (wanted, design, scenarios) is refining, not starting: it neither claims it nor changes its status, so a human can confirm a design drafted in conversation without anyone claiming it. "Design waiting for confirmation" is computed from the Design section and the gate, not written as a status.
- The human's said words, thoughts, changes and results are this deliverable's content; the ledger gives the timeline.
- What to do next is answered by `./loom next`.

So `requirements/` and `sessions/` are no longer hand-maintained files; they're deliverables in the ledger. Designs confirmed in `design/` and scenarios approved in `scenarios/` are products merged into main, and stay where they are.

Only two points are specific to framework development and stay in this practice: acceptance criteria are executable scenarios, so the entry condition for "done" is all scenarios passing, with evidence produced by a program; and what's changed is an engine that gets installed into other repositories, so there's a set of rules only for the engine source.

This practice lives in the framework repository's project extensions, not in an upstream module.

Why: a project extension is exactly the home for "a module belonging only to this project". Put into an upstream module, it would be installed into every game repository on upgrade, where it has no readers.

### Rules that hold on both sides exist only once

Rules have only one source: modules' rules directories, assembled by `./loom sync`. The rules the framework repository maintained by hand are split by the same test: those that still hold when the practice is swapped go into core, with the paired ones each merged into one; those that hold only for framework development go into the framework development practice.

The four tried out in the framework repository all passed this test and became Loom features:

- Done only with no loose ends. When a deliverable enters a finished status, it can't contain unresolved entries: what's left undone or undecided is either resolved or given a destination, the destination being another deliverable. This is a posting rule, checked by the engine.
- Priority is set by humans. What goes first is a judgment, filled only by humans like gate fields; `./loom next` sorts by it.
- Find by concept. A deliverable states which concepts it's about; checking for duplicates before writing something new, and finding related ones when taking over, both go through `./loom`.
- Standards go into the repository, not personal memory. Existing paired rules merged into one in core.

Why: when the same rule is written twice, changing one means remembering to change the other, and sooner or later one side grows something new first. That's exactly how these four grew only in the framework repository.

## What follows

A third kind of project (neither a game nor the framework) produces no new design: write a practice module. "Claims visible only on this branch" no longer exists, because claims went into the ledger. A snag opened in a game repository and handed upstream is a requirement in the framework repository. If the framework breaks, the lock isn't changed and development continues. In the project's history an upgrade is a one-line change. New machines, teammates and servers that get the repository use the same engine version. Testing "the engine doesn't know practices" no longer requires changing core's declarations: just enable another practice.

## What doesn't change

The engine's commands, the ledger, entry conditions, gates, claims, orders, the rules engine. The game-making practice only moved house; its content is unchanged. Scenarios are still the acceptance criteria approved by humans. Agents in game repositories still know the framework only through `./loom`, now because the engine isn't in front of them.

## Not verified

- Fetching the engine by the lock hasn't actually been run: the first fetch needs the source to be reachable; if the source is gone, machines that already fetched work as usual, and new machines can't fetch.
- The `./loom` in the repository is the only code that doesn't follow the lock (it finds the engine by the lock), and must be small enough to almost never change; it hasn't been written.
- The engine lives outside the project, but the Agent's shell can still read it; under "Trust first" it's enough that nobody walks into it by accident; whether that's so in each harness hasn't been tested.
- Once jitr's rules pack is assembled by `./loom sync`, how to attach the framework repository's existing profile hasn't been tried.
- "Priority" and "about" became ledger words (added to `design/engine-words.md`). Whether they work as well for game projects has only been tried in the framework repository.
