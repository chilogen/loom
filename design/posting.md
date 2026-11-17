# Only what is posted counts

Status: confirmed by a human (quantuzo, 2026-11-11).

## Essence

What a project recognizes depends only on whether it was posted, and there's only one path for posting: `./loom`. Status in the ledger and products merged into main are posted; sessions, worktrees and tool output can produce anything, but until posted it's all just candidates. Loom's process is the rules of posting — entry conditions, gates and claims are checked at posting time, and are structure already. It still looks like "conventions written for the model to read" only because there are paths around posting: editing ledger files directly, self-reported identity, filling gate fields on a human's behalf.

So making the process into structure isn't about encoding the process into how some harness is composed, but doing two things: block the paths around posting (how far to block, see "Trust first"); and give every participant (Agents, humans) an entry within reach.

A harness is something connected to `./loom`, not a platform Loom runs on. A harness's fidelity has only one measure: how many paths around posting remain inside it.

## Principles

Each principle is followed by its why. Implementation, interfaces, file lists and how each harness connects all follow from the principles and aren't enumerated here.

### Trust first

Loom is a collaboration environment that runs on trust. Whether a rule should exist depends only on whether it makes it easier for participants doing serious work to get it right: they get what they need, and don't take a wrong turn by accident. Making it impossible for participants deliberately going around is not a cost to pay now. So entrances come first, blocking comes later; blocking goes only as far as "nobody walks into it by accident".

Why: like a newly founded company, it shouldn't have too much process. The process is there to help AI do better, not to stop it doing wrong (quantuzo, 2026-11-11). Rules against mistakes help every time; rules against misconduct cost something at every step, buying a guarantee nobody needs at this stage.

### `./loom` explains everything itself

Roles, guides, commands, views, judgments waiting on humans, "can this identity do this" — all are output of `./loom`, with a schema. Whatever connects — harness, interface — knows nothing about Loom's modules and only asks `./loom` at its own moments. There are two connections: the command line, reachable by anything that can run a shell; and MCP, mounted as a tool by the harness, with the caller's identity given by the mounting side, not self-reported by the model. Files generated into harness directories are only caches of these answers. A connection can be a process (an MCP subprocess, an interface's local server), but the process holds no state: every answer re-reads the ledger, and killing it loses no facts.

Why: "the framework is a black box to Agents" extends to "the framework is a black box to harnesses too". How harnesses are connected holds no Loom knowledge, so adding a module touches no connection, and a harness changing its interface touches no module. "Rules arrive the moment you act" thus extends from rules to everything: the harness provides the moments, `./loom` provides the answers.

### Order: one role, one ID, one claim

"Handing to a role" is one complete unit, called an order. `./loom` gives each order everything it needs: role description, context slice, boundaries (where it may write, which credentials it may use), model tier, and the identity it posts with. An order lives as long as its claim: when the claim lapses, the identity lapses with it, and the old executor can no longer post. A session is only the order's current executor; if it breaks, another can pick up, so everything needed to pick up must already be posted. Orders are peers; they answer only to the ledger, not to each other; how an order uses sub-Agents inside is the harness's own business.

Why: "instructions give only an ID", "claiming is the only lock" and "the deliverable is the only context" used to stand separately, but they are three faces of one unit. Capability boundaries depend on the ID (a developer may only write the workspace of the requirement it claimed), so they can only be given per order, not per role. Parent-child sessions would pass conclusions back up the session tree, a channel of facts outside the ledger.

### Doing and judging each have their own entry

Agents do the work and post it through `./loom`, with identity. Humans judge through their own entry: a page generated from the schema, belonging to Loom, not to any harness, not going through a model. When a human states a decision in conversation, an Agent can also post it by proxy; both paths settle the same judgment. A judgment brought before a human is self-contained: what to judge, on what basis, what each option leads to — read in one place, made in one place. A judgment only holds for the version it saw at the time; if what it saw changes, it must be judged again. The ledger records how each judgment came about: made by the human by hand, or stated by an Agent by proxy; the project decides which judgments must be by hand.

Why: previously every human action went through an Agent's hands, so "judgment belongs to humans" could only rely on declarations and blocks. Trust shouldn't be staked on the harness; it should be readable from the ledger: with a different teammate or a different harness, you can still find how reliable the judgment was at the time. "Humans don't read files" thus extends to "humans don't type commands", and it holds in any harness, because the entry is Loom's own.

### A ladder

Each constraint is declared only once, landing at the lowest level the environment can support: absent (the path around doesn't exist), blocked (stopped by jitr at the moment of acting), told (written into the worldview). Harnesses differ only in which level each constraint lands at. The ladder governs paths around posting; posting's own rules don't change with the harness.

Why: the ladder is more natural the further down it goes, and being unable to do something is more natural than being blocked. The rules engine stays jitr, not redone per harness.

### What to do next is computed; doing it belongs to the harness

`./loom next` already computes who should do what, and `./loom order` gives one order everything it needs, including the workspace to continue in. Loom stops there: it launches no session and dispatches nothing. The coding harness the human is already talking to takes the order and carries it out, with its own sub-Agents, worktree switching and sessions. How far things have got is recorded in the ledger's claims, so any conversation, on any machine, picks up from `./loom next`; claiming is still the only lock. What to do first, and whether to keep going after several rounds without converging, are judgments: they go before a human.

Why: "what can be computed isn't written", nor handed to a model to do — and what a harness already does isn't redone. A dispatcher of Loom's own (the earlier `./loom run`) was a second orchestration layer over tools that already orchestrate, and every addition to it was complexity the project didn't need (quantuzo, 2026-11-15; REQ-5). Everything stateful in a session (to-dos, task boards, goals, plans) is a draft, and whatever must outlive the session has to be posted.

### The harness is a swappable executor

Which role uses which harness and which model is decided by humans: the model tier is project config that an order carries, and the harness is whichever one took the order. The harness's permissions govern safety (whether it can touch something), Loom's gates govern judgment (whether it should be done), each configured separately.

Why: the framework is game-engine-agnostic, and likewise model-agnostic and harness-agnostic. The review role can use another vendor's model, making "producing and judging are separate" more real. Mixing safety and judgment means loosening one loosens the other.

### Loom doesn't touch models

Loom has only one kind of output: answers to questions. It calls no model, launches no session, and doesn't read the messages and tool calls in a session. Anything that needs to see inside a session isn't Loom's business: if an order gets stuck, Loom only knows its claim has gone quiet, and lets another executor take it over.

Why: Loom is orchestration, the harness is the model's loop, and that's the boundary. The harness's own orchestration (goals, task boards, sub-Agents) overlapping with Loom is intentional, because facts must outlive the harness. But once Loom looks inside sessions, it starts redoing the harness, and has to redo it for every harness.

### The ledger records provenance

Every piece of evidence and every judgment records how it came about when posted: produced by a program, self-reported by an Agent, reviewed by another order, made by a human by hand, stated by an Agent by proxy. Entry conditions can require provenance, not just content.

Why: models don't follow every sentence written for them. Only two things are guaranteed: results a program can check at posting time, and actions that can be blocked at the moment of acting; the rest is merely said. If entry conditions only check "was it written", what was said and what was checked can't be told apart in the ledger. Human judgments recording "by hand or by proxy" is a special case of this principle.

### Two kinds of record, each recording one thing

Session logs record "how it happened": private and disposable. The ledger records "what is true", shared by the team in git. When issuing an order, the harness can give `./loom` a session locator, which `./loom` only stores and never reads; it's only for that harness's interface to jump back to the session, and if it goes stale no fact is lost.

Why: facts live in one place only. The model sees the ledger through `./loom`, and what it sees is recorded by the session log, so these are two sides of the same thing, not two sources of facts.

## What follows

Changing harnesses, mixing several harnesses, multiple people collaborating, the human being absent, a harness changing its interface, adding a module — none produce a new design: the first four because neither facts nor what comes next live in the harness, the last two because how harnesses are connected holds no Loom knowledge. The only question a new harness must answer: which moments it provides, and which paths it can block.

## In dsh

dsh (DeepSeek Harness, `github.com/deepseek-ai/deepseek-harness`) is all plugins, with composition as configuration, so every path on the local machine can be brought to the bottom rung of the ladder by configuration alone, and running orders also needs only configuration, no dsh plugin. One path can't be blocked by configuration: dsh's sandbox doesn't govern reads or the network, so if the session's shell can read credentials it can push the remote ledger and main directly. In dsh this path lands on "blocked"; to land on "absent", the order's execution environment must not have those credentials at all (an isolated execution environment, with pushing done by `./loom`), which is a matter for the environment, not the harness.

- An order is a profile patch: the role's persona, only the tools this role needs, `./loom` mounted as MCP in this session's scope, writes limited to this order's worktree, jitr bridged in via hooks.
- Agents' orders run headless or via SDK, as peer root sessions; an order isn't dispatched by another order as a sub-Agent.
- The human's conversation uses the web. Loom's page is Loom's own; opening dsh's built-in right-sidebar browser tab via config puts it beside the conversation; docking automatically at startup needs a client plugin, which is polish and carries no facts. dsh's MCP doesn't support elicitation, so judgments go only through the page.
- dsh's approvals only cover safety; its goals, to-dos, plans and team task board don't carry Loom's facts.

## Shape

`./loom open` opens the human's conversation per project config, with Loom's page beside it: the top of the page is always "waiting on you", with the board computed from the ledger below. Whose window the outer layer is depends on the harness's interface capabilities (in dsh it's dsh's window, with the page docked in the sidebar); humans type the same command in any harness, because which harness is used is set by the project, not chosen by the human each time.

The human states an idea, tries a prototype if the direction is uncertain, talks about feel, says "this is it". The design and scenario cards wait for the human: the human approves on the card, or says so in conversation and an Agent posts it by proxy. From then on the work moves on its own: several requirements in parallel each in its own workspace, each landing once its acceptance passes, until a playable build appears on the board. The human plays, jots things down, and picks a destination for each item on the triage card.

The human closes the laptop and nothing is lost; a teammate's machine or a server carries on. Tomorrow, opening it in another harness, the board, cards and ledger are all the same; the only difference is that a few paths went from "absent" to "blocked", and the ledger says so.

With no conversation open, the human's entry still works: judgments waiting on a human don't depend on any session being present.

## What doesn't change

The ledger, entry conditions, gates, claims, the rules engine. These are the ledger, and the engine knows only them.

requirements, loops, roles and how work is split are the practice, declared by modules, and the engine knows none of these words; what a practice is is in `design/project.md`, and it can be replaced wholesale mid-project with the ledger still holding together. The two designs have only one point of contact: checks the practice declares are run at posting time.

The entry guide is just what the human's conversation looks like when it hasn't taken any order; it isn't another role. Claude Code usage is kept in full.

## Not tested

- Whether processes started by MCP in dsh run outside the bash sandbox (`./loom` must be able to write the ledger, while the session's shell must not).
- Which git credentials a dsh session's shell can actually read (deciding how wide the "push directly to the remote" path is under the default config).
- Connecting jitr in dsh: jitr ships an install target for DeepSeek Harness (listed by `jitr status`), not installed or run on this machine.
