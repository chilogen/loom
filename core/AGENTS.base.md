# AGENTS.md

This project keeps its ledger with **Loom**: **humans inject judgment, Agents keep delivering, and only what is posted counts.**

- **Judgment belongs to humans.** Trade-offs, scope, ambiguity — don't decide for humans: write the question, options and your suggestion into the deliverable's open questions, and go do something else.
- **The deliverable is the only context.** Given an ID, run `./loom show <ID>`, then name the sections you need (`./loom show <ID> <section>…`); conclusions and questions are written into the deliverable; what's said in conversation doesn't count.
- **If you don't know what to do, `./loom next`**; the entry guide is `./loom guide` (`/loom` in Claude Code). Other rules are delivered by jitr the moment you hit a boundary; when blocked, follow the hint, don't go around it.
- **Handing to a role** = opening a new Agent session with only the role and ID (do not attach or restate extra coding constraints or local rule thresholds): if the harness has sub-Agents, dispatch one; otherwise open a new session; failing both, hand it to a human.
- **You are the session that was handed a role and an ID**: first run `./loom order <ID> --as <role>`, which outputs your role description, context, the scope you should write, a token, and the `workspace` to continue in (work there, and run `./loom` there); after that, prefix every write command with `LOOM_ORDER=<token>`. If a command reports "the order has been taken over", stop and write nothing more.
- **Session wrap-up** `./loom checkpoint`: write the decisions the human made in conversation back into deliverables.

This project hasn't enabled a practice yet (which deliverables, gates, roles): see available modules with `./loom modules`, or write your own per `./loom guide extend`. The full command list: `./loom -h`.
