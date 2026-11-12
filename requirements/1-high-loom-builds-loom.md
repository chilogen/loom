# Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs

Raised by: quantuzo, 2026-11-11
Design: none yet (related: `design/engine-words.md` "Ledger words belong to the engine", "core has no private channel", `design/posting.md` "What doesn't change")
About: practice, module, framework development, rule

Currently developing Loom and developing games with Loom are two separate things. Game repositories have the ledger, deliverables, gates, claims, `./loom next`; the framework repository has hand-maintained files: `requirements/`, `design/`, `scenarios/todo/`, `sessions/`, plus a set of rules that only apply here (`.jitr/units/`). Both say the same thing — humans inject judgment, Agents do the work, what isn't posted doesn't count — but each did it separately:

- One thing in `requirements/` corresponds to a thread not yet finalized.
- A human confirming the design and approving the scenarios corresponds to the finalization gate; scenarios correspond to acceptance criteria.
- The thoughts, changes and results in `sessions/` correspond to a task's approach, evidence and the ledger's timeline.
- `Priority:` and `About:` plus `grep` correspond to `./loom next`.
- "Done only with no loose ends" should hold in game repositories too; right now only the framework repository's rules say it.

What's wanted: the framework repository is itself a Loom project. There's only one ledger (ledger, entry conditions, gates, claims, rules engine); framework development and game development differ in practice, each declared by a module. Rules that hold on both sides are written in one place only; only what's specific to framework development (acceptance criteria are executable scenarios; what's changed is an engine that gets installed into other repositories) stays in its own practice.

Priority: after "Changing one part of the engine doesn't require reading the whole engine first" (quantuzo, 2026-11-11); that was finished on 2026-11-12, so this can start.

To think through first:

- The engine no longer knows words like thread, task and build: swap core's declarations for another vocabulary and commands work as usual (scenario `practice-swapped`). But the core module is still always enabled and holds two kinds of things: what every project needs (general rules, adapters, the entry guide, ledger config like how long until a claim counts as interrupted), and the game-making practice (thread, task, build, two gates, six roles, three loops). The framework repository uses a different practice, so first decide which parts of core every project needs. Bootstrapping is the most direct test of "the engine doesn't know practices".
- The engine being changed also runs its own development flow: breaking it would block itself. The framework repository needs a locked version like game repositories.
- Which of the things tried out in the framework repository this time (done only with no loose ends, requirements with human-set priority, find by concept, standards in the repository rather than personal memory) should become Loom features is decided along with this work; don't patch both sides separately.
