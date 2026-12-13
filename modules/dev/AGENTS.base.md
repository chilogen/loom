# AGENTS.md

This project is developed with **Loom**: **humans inject judgment, Agents keep delivering, and only what is posted counts.**

- **Find work with `./loom next`.** For delegation follow `./loom guide`. One thing is one requirement (`REQ-`): `./loom order <ID> --as developer` takes it (that is the claim) and names the `workspace` prepared for it — continue there, and prefix every write command with `LOOM_ORDER=<token>`. A small problem is a defect (`FIX-`), which lands the same way; main changes only by landing. If a command reports "the order has been taken over", stop and write nothing more.
- **Judgment belongs to humans.** The design needs human confirmation and the scenarios human approval before building can start; which goes first, and whether to drop a requirement, are also decided by humans. Trade-offs, scope, ambiguity: write them as open questions in the requirement and ask, don't decide.
- **The deliverable is the only context.** Given an ID, run `./loom show <ID>`, then name the sections you need (`./loom show <ID> <section>…`); conclusions and questions are written into it through `./loom`; what's said in conversation doesn't count.
- **Accept against the scenarios.** A requirement reaches done only when the project's acceptance passes (loom.toml `[module.dev] verify`); when a scenario fails, change the code, not the scenario.
- **Post defects as you find them.** When code doesn't do what a confirmed design or approved scenario says: `./loom new defect "…" --set violates=<REQ> --set repro="…"`, then continue what you were doing.
- **No need to memorize rules.** The entry guide is `./loom guide` (`/loom` in Claude Code); other rules are delivered by jitr the moment you hit a boundary. **Session wrap-up**: `./loom checkpoint`.

The full command list: `./loom -h`.
