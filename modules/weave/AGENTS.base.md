# AGENTS.md

This project develops a game with **Loom**: **humans inject judgment, Agents keep delivering.**

One feature is one **thread** (`THREAD-`): idea → prototype → spec ⟨finalization gate⟩ → tasks (`TASK-`) → thread closed into main → build (`BUILD-`) → playtest → feedback ⟨triage gate⟩ → a new thread or task.

- **Judgment belongs to humans.** Fun, feel, art trade-offs, scope changes, spec ambiguity — don't decide for humans: write the question, options and your suggestion into the thread's `## Open questions`, set the task to `blocked`, and go do something else.
- **The deliverable is the only context.** Given an ID, run `./loom show <ID>` (for just one block: `<ID>#spec`, `<ID>#AC-2`); conclusions and questions are written into the deliverable through `./loom` (the ledger; `.ledger/` is a read-only snapshot); what's said in conversation doesn't count.
- **Every change has a basis.** Change requests that don't come from the spec — bugs, small changes a human mentions in passing, infrastructure needs, problems you run into yourself — are first recorded as feedback with `./loom report "<symptom>"`; don't change the code directly.
- **If you don't know what to do, `./loom next`**; the entry guide is `./loom guide` (`/loom` in Claude Code). Other rules are delivered by jitr the moment you hit a boundary; when blocked, follow the hint, don't go around it.
- **Handing to a role** = opening a new Agent session with only the role and ID: if the harness has sub-Agents, dispatch one; otherwise open a new session; failing both, hand it to a human.
- **You are the session that was handed a role and an ID**: first run `./loom order <ID> --as <role>`, which outputs your role description, context, the scope you should write, and a token; after that, prefix every write command with `LOOM_ORDER=<token>`. If a command reports "the order has been taken over", stop and write nothing more.
- **Session wrap-up** `./loom checkpoint`: write the decisions the human made in conversation back into deliverables.

Before starting, read `project/vision.md` (what this game is) and `project/tech-stack.md` (build / run / test commands). The full command list: `./loom -h`.
