---
id: REQ-1
title: Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs
---
# REQ-1 Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve. The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-1 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
The three "to think through first" items in the requirement are three faces of one root cause: what a project consists of hasn't been made clear. Once it is (a locked engine, one practice, the project's own content), each of the three becomes a principle: what stays in core, how the framework repository avoids blocking itself, where the things tried out belong. The design draft `design.md` is written from that sentence.

**Current state as read**

- There are four places where the engine uses core by name: the registry always enables it first; the ledger's config is read from its `[config]`; new projects lay out its scaffold; the start of `AGENTS.md` takes its `AGENTS.base.md`.
- Of core's rules, those about posting (go through `./loom`, gate fields belong to humans, generated files aren't edited by hand, the locked engine isn't read or changed, wrap-up reconciliation) still hold when the practice is swapped; the files hard-coded in `loom.no-prototype-import` and `loom.doc-budget`, and most of `AGENTS.base.md`, are about making games.
- The global `loom` handing off to `.loom/loom.py` inside a project already exists: the version the project locked wins over the one installed on the machine — that direction was already settled, only the lock takes the form of a copy.
- The paired rules in the framework repository are three (concept names, where constraints go, personal memory), with `loom-dev.twin-rules` reminding to keep them in sync.

**Approaches dropped**

- core untouched, with the framework development practice layered on top: the framework repository would carry a set of unused threads, tasks and builds, and "swapping the practice" would only ever hold in scenarios.
- Adding a "practice" concept to the engine (a separate item in project config): modules can already declare everything about a practice, and the engine knowing one more word buys nothing.
- Putting the framework development practice into an upstream module: it would be installed into every game repository.
- Writing the locked copy into the repository (what game repositories do now): writes out something computable; the framework repository has two copies of the source, and game repositories need three rules to block reading and editing it; the upgrade diff is the whole engine.
- Only the framework repository's engine computed from commits, with game repositories still writing it into the repository (first draft): two paths for two kinds of project. Dropped after quantuzo asked.
- Run the version installed on the machine, with no version recorded in the repository (the direction quantuzo suggested): which version did the posting isn't in git, and another machine might write the same ledger with a different version. Keeping half of it: the engine lives outside the project; adding a one-line lock.
- No lock, with the development flow running the workspace's engine directly: a half-finished change would make posting impossible.
- `sessions/` stays, and the ledger records another copy: two homes for the same thing.
- Snags made into a separate module: the engine missing a piece happens under any practice, it passes core's test, and there's no reason to make projects enable it separately.

**Unverified assumptions**

- See "Not verified" in `design.md`.
- Project extensions declare deliverable kinds, gates and entries through the same registration as core; putting a whole practice in an extension hasn't been tried on its own.
- How the eleven things in the existing `requirements/` and the four existing sessions get into the ledger: per "built from scratch", no migration; requirements are posted afresh, and old sessions stay in git history.

**Scenarios to put to a human for approval after the design is confirmed**

- A project with only core enabled and no practice: commands work as usual, and words like thread never appear. Checks "core is the ledger's module".
- When choosing another practice for a new project, the scaffold and `AGENTS.md` come from that practice. Checks the same principle.
- A freshly generated project has no copy of the engine, only a one-line lock; `./loom` works as usual. Another checkout of the same repository uses the same version. Checks "The engine doesn't live in the project".
- In a copy of the framework repository: break the workspace's engine, and `./loom next` answers as usual; the new one is used only after the lock is changed. Checks the same principle.
- A requirement goes from wanted to done: without a confirmed design it can't go to building, without all scenarios passing it can't be done, and the claim is visible from another branch. Checks "the framework development practice".
- A deliverable with unresolved entries can't enter a finished status; once their destinations are written it can. Checks "Done only with no loose ends".
- `./loom next` sorts by the human-set priority; an Agent filling in priority is refused.
- Related deliverables can be found by concept.

**Priority**

1. Give the design to a human to confirm.
2. Give the scenarios to a human to approve.
3. Split core: the game-making practice moves into a module, and the engine no longer reads core by name. All existing scenarios should still pass.
4. The four features go into the engine and core.
5. The framework repository becomes a project: the lock, the practice extension and the rules come in, requirements are posted, `requirements/`, `sessions/` and the hand-written rules retire, and `AGENTS.md` becomes generated.

**Settled while drafting scenarios (visible in the scenarios, awaiting human approval)**

The design doesn't say what the commands look like. Scenarios can only assert visible behavior, so the following were my choices, to be approved or changed together when the human approves the scenarios:

- The game-making practice module is called `weave` (its design is `design/weave.md`). `loom init <dir>` uses it when nothing is chosen; `--practice <module-dir>` chooses another, which becomes the new project's own extension.
- The lock is one line in `loom.lock`: `<source> <commit>`. The framework repository's source is `.` (this repository itself). Fetched engines live under `$XDG_CACHE_HOME/loom/`, one per commit.
- How scenarios run the workspace source: commit the workspace into a temporary upstream repository and point the project's lock at it. That way `./loom` still runs only by the lock, with no "ignore the lock this once" loophole. `scenarios/run` is changed this way when implemented.
- Requirements have one more status than the design: wanted, design, scenarios (awaiting scenario approval), building, done. Each of the two gates guards one status transition (Confirm design: design → scenarios; Approve scenarios: scenarios → building), so a judgment card's options can say "where it goes once chosen". Approach dropped: two gates guarding the same transition, where one card can't approve the other card's field.
- What to run for acceptance when done is the framework development practice's config `verify`, default `scenarios/run`. In scenarios it's replaced with `true` / `false`; otherwise a scenario would run all the scenarios again inside itself.
- Priority is the field `priority`, values high, mid, low, with unset ones last; filled only by humans, the same path as gate fields (`LOOM_GATE_BY`).
- About is the field `about`; looking up by concept is `./loom about [concept]`.
- No loose ends: checked on entering any terminal status (done, dropped), not just "finished".

Not written as scenarios: "standards go into the repository, not personal memory" merged two paired rules into one in core, a move of rules with no command behavior to assert. "The lock only moves to commits where all scenarios pass" has no assertion: verifying it in a scenario would mean running all scenarios inside a scenario.

**Settled during implementation**

- quantuzo doesn't add a "scenarios awaiting approval" status: the two gates guard the same transition (in design → building). So the engine has to support "confirm only, without changing status", with each gate recording its own basis.
- `$LOOM` in scenarios points to the temporary upstream rather than the workspace: otherwise `loom init` from the workspace in a scenario would lock to a commit that doesn't yet contain the workspace changes.
- How a practice fills config for core's rules: the game-making scaffold adds its own files in `loom.toml [module.core] conventions`.
- The entry guide no longer lets a practice override it wholesale (the general half would be written twice); instead the practice continues it.
- The ledger is set up at `.ledger/` in the main checkout, branch `ledger`, not pushed; to see claims across machines, change `loom.toml [ledger] push` to true.
- The framework repository's lock must point to a commit containing the new engine, so it takes two commits: first commit the engine, then change the lock.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- The requirement is claimed from `requirements/` into this session.
- New design `design/project.md` (confirmed by quantuzo): a project is one locked engine version, one practice, and the project's own content; core keeps only what holds when the practice is swapped; the engine doesn't live in the project, and the repository has only a one-line lock; the framework development practice is the framework repository's own extension; rules that hold on both sides exist only once.
- `design/engine-words.md`: "priority" and "about" added to the ledger words the engine knows (a consequence of the new design).
- `requirements/1-high-readable-page.md`: used to preserve "copy `.loom/` into a game repository and it runs", now "depends only on the Python standard library and runs once the engine is fetched" (quantuzo agreed to fold it into this one).
- The framework code hasn't been touched yet.
- `scenarios/todo/` gains eight scenario drafts, all marked "awaiting human confirmation": `practice-swapped.sh` (changing the approved one, replacing it once implemented), `init-with-practice.sh`, `engine-by-lock.sh`, `framework-own-engine.sh`, `requirement-to-done.sh`, `no-loose-ends.sh`, `priority-by-human.sh`, `find-by-concept.sh`.
- core split: the game-making parts of core (thread, task, build, decision, two gates, six roles, three loops, problem reports, the game repository scaffold, examples, two rules, two docs) moved into module `modules/weave/`; core keeps only the rules for posting, adapters, the general half of the entry guide, how to write extensions, and snags. The branching doc moved to `modules/branching/docs/`. The five modules depending on the game-making practice declare `requires = ["core", "weave"]`.
- The engine no longer reads core by name: the ledger's settings (how long until a claim counts as interrupted, `AGENTS.md` line budget) are engine defaults, overridden by the project in `loom.toml [settings]`; the start of `AGENTS.md` is given by the practice's `AGENTS.base.md`; the entry guide is joined from core's half plus the practice module's `skills/loom/` of the same name.
- `loom init <dir> [--practice <practice>]`: used to always lay out a game repository's scaffold; now the scaffold comes from the practice, default weave, and given a module directory it's copied in as the new project's own extension.
- The engine doesn't live in the project: `loom init` and `./loom upgrade` used to copy the engine into `.loom/`; now the project has only one line in `loom.lock` (source, commit), and `./loom` fetches the engine by the lock into `$XDG_CACHE_HOME/loom/<commit>/`, refetching if lost. `./loom upgrade` only changes the lock and reassembles the generated files. The generated-file list moved from the lock to `loom.generated`. Deleted `migrations/` and the three rules blocking reads and writes of `.loom/`.
- No loose ends: on entering any terminal status, entries that can be checked or carry a destination must be resolved or have a destination, checked by the engine.
- Priority: the field `priority` (high, mid, low) is filled only by humans (by hand or `LOOM_GATE_BY`), and `./loom next` sorts each group by it.
- About: the field `about`; `./loom about [concept]` looks up by concept, and creating lists those with the same concept.
- Gates: a kind of deliverable can have more than one gate, each recording its own basis digest (`basis_<gate>`); a human can confirm only, without changing status (the option writes the gate field with an empty value); if the basis changes after confirmation, it can't enter the next status until a human confirms again. Hooks can write into deliverables (evidence produced by a program).
- The framework repository becomes a project: `loom.toml`, `loom.lock`, a generated `AGENTS.md` etc.; the framework development practice is in `project/extensions/loom-dev/` (requirement REQ, the two gates confirm design and approve scenarios, running `scenarios/run` on done, role developer); the rules in `.jitr/units/` moved into its `rules/`, three paired ones merged into the existing one in core, and three — requirement format, session records, paired sync — retired along with the hand-written files.
- `scenarios/run`: commits the workspace source into a temporary upstream, with `$LOOM` pointing to it and `$GAME`'s lock pointing to it; the engine cache and jitr registration live in this run's own directories.
- Two places in approved scenarios changed: `practice-swapped.sh` was replaced wholesale with the newly approved one; the example path in `fresh-game.sh` changed from `core/examples` to `modules/weave/examples` (only the location; the asserted behavior didn't change).
- The framework repository's lock moves to f7540b3: from here on ./loom runs the locked version

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-12 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
- [x] L-1 After merging, attach the rules pack to jitr: the framework repository's existing jitr profile is still registered with the old .jitr/units; run ./loom setup in the main checkout to connect .jitr/loom → REQ-13
- [x] L-2 The ledger isn't pushed now (loom.toml [ledger] push = false), so claims are only visible on this machine; whether to push to the remote is for a human to decide → REQ-14
- [x] L-3 "The lock only moves to commits where all scenarios pass" is just a convention now; ./loom upgrade doesn't check it → REQ-15
