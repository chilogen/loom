# Thoughts

The three "to think through first" items in the requirement are three faces of one root cause: what a project consists of hasn't been made clear. Once it is (a locked engine, one practice, the project's own content), each of the three becomes a principle: what stays in core, how the framework repository avoids blocking itself, where the things tried out belong. The design draft `design.md` is written from that sentence.

## Current state as read

- There are four places where the engine uses core by name: the registry always enables it first; the ledger's config is read from its `[config]`; new projects lay out its scaffold; the start of `AGENTS.md` takes its `AGENTS.base.md`.
- Of core's rules, those about posting (go through `./loom`, gate fields belong to humans, generated files aren't edited by hand, the locked engine isn't read or changed, wrap-up reconciliation) still hold when the practice is swapped; the files hard-coded in `loom.no-prototype-import` and `loom.doc-budget`, and most of `AGENTS.base.md`, are about making games.
- The global `loom` handing off to `.loom/loom.py` inside a project already exists: the version the project locked wins over the one installed on the machine — that direction was already settled, only the lock takes the form of a copy.
- The paired rules in the framework repository are three (concept names, where constraints go, personal memory), with `loom-dev.twin-rules` reminding to keep them in sync.

## Approaches dropped

- core untouched, with the framework development practice layered on top: the framework repository would carry a set of unused threads, tasks and builds, and "swapping the practice" would only ever hold in scenarios.
- Adding a "practice" concept to the engine (a separate item in project config): modules can already declare everything about a practice, and the engine knowing one more word buys nothing.
- Putting the framework development practice into an upstream module: it would be installed into every game repository.
- Writing the locked copy into the repository (what game repositories do now): writes out something computable; the framework repository has two copies of the source, and game repositories need three rules to block reading and editing it; the upgrade diff is the whole engine.
- Only the framework repository's engine computed from commits, with game repositories still writing it into the repository (first draft): two paths for two kinds of project. Dropped after quantuzo asked.
- Run the version installed on the machine, with no version recorded in the repository (the direction quantuzo suggested): which version did the posting isn't in git, and another machine might write the same ledger with a different version. Keeping half of it: the engine lives outside the project; adding a one-line lock.
- No lock, with the development flow running the workspace's engine directly: a half-finished change would make posting impossible.
- `sessions/` stays, and the ledger records another copy: two homes for the same thing.
- Snags made into a separate module: the engine missing a piece happens under any practice, it passes core's test, and there's no reason to make projects enable it separately.

## Unverified assumptions

- See "Not verified" in `design.md`.
- Project extensions declare deliverable kinds, gates and entries through the same registration as core; putting a whole practice in an extension hasn't been tried on its own.
- How the eleven things in the existing `requirements/` and the four existing sessions get into the ledger: per "built from scratch", no migration; requirements are posted afresh, and old sessions stay in git history.

## Scenarios to put to a human for approval after the design is confirmed

- A project with only core enabled and no practice: commands work as usual, and words like thread never appear. Checks "core is the ledger's module".
- When choosing another practice for a new project, the scaffold and `AGENTS.md` come from that practice. Checks the same principle.
- A freshly generated project has no copy of the engine, only a one-line lock; `./loom` works as usual. Another checkout of the same repository uses the same version. Checks "The engine doesn't live in the project".
- In a copy of the framework repository: break the workspace's engine, and `./loom next` answers as usual; the new one is used only after the lock is changed. Checks the same principle.
- A requirement goes from wanted to done: without a confirmed design it can't go to building, without all scenarios passing it can't be done, and the claim is visible from another branch. Checks "the framework development practice".
- A deliverable with unresolved entries can't enter a finished status; once their destinations are written it can. Checks "Done only with no loose ends".
- `./loom next` sorts by the human-set priority; an Agent filling in priority is refused.
- Related deliverables can be found by concept.

## Priority

1. Give the design to a human to confirm.
2. Give the scenarios to a human to approve.
3. Split core: the game-making practice moves into a module, and the engine no longer reads core by name. All existing scenarios should still pass.
4. The four features go into the engine and core.
5. The framework repository becomes a project: the lock, the practice extension and the rules come in, requirements are posted, `requirements/`, `sessions/` and the hand-written rules retire, and `AGENTS.md` becomes generated.
