# 00 · Overview

> **Humans inject judgment, Agents keep delivering. One feature is one thread, woven from idea to closing the thread; humans step in only at the two moments where "you have to play it yourself".**

This is the first, and almost the only, document to read. Details are in [10-thread](10-thread.md) (writing deliverables) and [40-branches](40-branches.md) (branches, ledger, assets); no need to memorize rules — jitr puts each one in front of you the moment you hit a boundary.

## 1. One picture

```
               Ideation loop (human-led)                  Production loop (Agent-led)               Playtest loop (human-led)
  idea ─▶ THREAD sketch ─▶ prototype ─▶ review ═finalize═▶ production ─▶ TASK ×N ─▶ done ─▶ BUILD ready ─▶ feedback ═triage═▶ triaged
   ▲            (prototype: humans play, Agents tune)  (spec)          (claimed in parallel, reviewed)  (thread closed into main)   (humans play, jot things down)  (Agents summarize)    │
   │                                                                                                                       │
   └──────────── new thread (feel, design, new ideas) ◀─────────────────────────────┬──────────── task (bug, spec not met) ◀──────────────┘
```

`═…═` are human gates; every other step is driven by Agents.

## 2. Three things

| Deliverable | What it is | Who writes it |
|---|---|---|
| **thread** `THREAD-` | The full record of a feature: core experience → prototype and tuning → spec → open questions → log. **How far it's written is how far the thread has got.** | Humans write the core experience; the design Agent writes the prototype and spec |
| **Task** `TASK-` | The smallest unit that can be claimed in parallel. Its basis is a finalized thread or triaged feedback (bugs and small changes bundled into fix tasks) | The planning Agent splits and bundles, the implementation Agent does it, the review Agent reviews |
| **Build** `BUILD-` | A playable version, with its playtest logs, feedback (including everyday problem reports from `./loom report`) and conclusion | The integration Agent makes it; humans play; the playtest analysis Agent summarizes |

There's also `ADR-` (decision), recording long-lived decisions across features. Deliverables all live in the shared ledger (`refs/loom/ledger`, read-only snapshot at `.ledger/pipeline/`), and every branch and Agent sees the same copy.

Chain example:

```
THREAD-0001 ─▶ TASK-0001..0003 ─▶ BUILD-0001 ─┬─ FB-1 (feel) ──▶ THREAD-0002
                                              └─ FB-2 (bug) ───▶ TASK-0004
```

## 3. Statuses

```
THREAD  sketch → prototype → review ⟨finalize⟩→ production → done          (humans may set parked / dropped at any time)
TASK    todo → doing → review → done                                  (doing ⇄ blocked; any → cancelled)
BUILD   building → ready → feedback ⟨triage⟩→ triaged                    (building → broken)
ADR     proposed → accepted → superseded
```

For small changes that need no prototype, a thread can draft the spec straight from `sketch` into `review`. Change status with `./loom set <ID> status=<x>`: it first checks entry conditions (required fields, required sections, open questions cleared, human gates), then runs module hooks, refusing and telling you what's missing if anything isn't met.

## 4. Humans only step in here

| Gate | Moment | Human answers | Fills |
|---|---|---|---|
| **Finalization gate** | thread `review → production` | I've played the prototype and read the spec — is this it? | `approved_by` |
| **Triage gate** | build `feedback → triaged` | Where does each of these FBs go? (task / new thread / ignore) | the `→` at the end of each FB, `triaged_by` |

Triage isn't only at gates: problem reports recorded by `./loom report` also get their destination from a human (to-fix / new thread / ignore); what a human asks for in person counts as triaged on the spot.

Plus an always-available **reverse channel**: whenever an Agent runs into an experience trade-off or spec ambiguity, it writes it into the thread's `## Open questions` and sets the task to `blocked`. And two things humans already do — writing down ideas, playing prototypes and builds — are judgments in themselves and need no extra gates.

`./loom next human` gathers everything waiting on humans; `./loom next human --json` makes each judgment a self-contained card: what to judge, the original text of the basis, what each option writes, what happens after choosing (basis and options are declared by modules in `[[gates]]`).

Human judgments have two entries, settling the same judgment, and the ledger records which one (the [by hand] [by proxy] in `./loom history`):
- **By hand**: `./loom open` starts a local page with the cards waiting on a human at the top; clicking an option posts it. The page is Loom's own and doesn't go through a model; the server holds no state.
- **By proxy**: when a human states a decision in conversation, the Agent posts it on their behalf with `LOOM_GATE_BY=<human> ./loom set …`; it **must not** do so based on guesses.

**An approval only holds for the version seen at the time.** Passing a gate records a digest of the basis (`basis_<gate>` in front matter); if the basis changes later, the deliverable reappears in `./loom next human`, and it and the deliverables derived from it drop out of other to-dos until approved again. The status doesn't roll back: expiry is computed.

Question format:

```markdown
- [ ] **Hit while dashing** (from TASK-0002, implementer-1): does getting hit during a dash interrupt the dash?
  - Option A: interrupt (consistent with the prototype, "the dash has to be risky")
  - Option B: don't interrupt, only lose health
  - Suggestion: A
```

The human answers: check it and write down the decision, `- [x] **Hit while dashing** … → **A** (director, 2026-11-05)`. The design Agent then folds the conclusion into the spec and logs a line in `## Log`.

## 5. Three loops

| | Ideation | Production | Playtest |
|---|---|---|---|
| Answers | Worth doing? Does it feel right? Can it be done? | How to build it right to spec and testably? | On a real build, is it fun? |
| Led by | humans (with heavy help from the design Agent) | Agents (humans step in only when blocked) | humans (organized by the playtest analysis Agent) |
| thread stage | `sketch` `prototype` `review` | `production` → `done` | build `ready` → `triaged` |
| Code | `prototypes/<thread ID>-*/`, disposable and allowed to be messy, but runnable with one command, all parameters tunable | `game/` `tools/` `assets/`, written only per the finalized spec | no code |

**Prototypes are disposable; specs must not be vague.** Prototypes go for speed; the spec is the only thing production recognizes: every AC states how it's verified, every tunable parameter's default comes from the prototype tuning log, every PQ is an observational question that doesn't lead the playtester.

## 6. Roles

| Role | When it steps in | Hands over at | Doesn't do |
|---|---|---|---|
| Human · creative director | writes ideas, plays prototypes, plays builds | the two gates, open questions | — |
| `loom-designer` design | thread in the ideation stage | thread `review` | doesn't judge whether the prototype is good, doesn't approve specs, doesn't touch production code |
| `loom-planner` planning | thread `production` with no tasks | task `todo` | doesn't write code or change specs |
| `loom-implementer` implementation | task `todo` with dependencies done | task `review` | doesn't change spec values, doesn't review or merge its own tasks |
| `loom-reviewer` review | task `review` | task `done` and merged, or sent back to `todo` | doesn't fix code on the side |
| `loom-integrator` integration | all of a thread's tasks `done` | thread `done`, build `ready` | doesn't judge whether it's fun |
| `loom-playtest-analyst` playtest analysis | the build has playtest logs | build `feedback` | doesn't triage |

**Producing and judging are separate**: the role that made something never judges whether it's good. **Instructions give only an ID**: handing to a role = opening a new Agent session with only the role and ID (if the harness has sub-Agents, dispatch one; otherwise open a new session and have it run `./loom role <role>`; failing both, hand it to a human); it gets context itself with `./loom show`. **Claiming is the only lock**: `./loom start TASK-x --as <role>` claims atomically on the ledger; if it fails, pick another.

These three sentences are three faces of one unit, called an **order**: `./loom order <ID> --as <role>` outputs a JSON — role description, context, the scope to write (declared by modules' `[[writable]]`, not enforced), model tier (the role file's `model`, overridden by the project with `loom.toml [roles.<role>]`), and the token for posting. Taking an order is claiming; writes with `LOOM_ORDER=<token>` check the token, and once the order is taken over with `--takeover`, the old token can no longer post. Writes without a token are let through as before: that's how a human's conversation works when it hasn't taken an order. Tokens only guard against accidents; they aren't secret or tamper-proof.

**Driving is a program**: `./loom run` follows `./loom next` and dispatches orders one by one to the project's configured launch command (`loom.toml [run] command`, `{order}` is the order file), stopping and listing what's left when only human work remains. It has no state of its own, calls no model, and anyone can run it; roles declaring `interactive: true` (design) aren't dispatched; if an order finishes without the ledger changing, or a round dispatches 3 times without converging, it stops dispatching and lists it for a human.

## 7. How rules arrive

Loom's rules come in three layers, more "natural" the further down:

| Layer | Where | When it takes effect |
|---|---|---|
| Worldview | `AGENTS.md` (a few lines) | always: judgment belongs to humans, the deliverable is the only context, if you don't know what to do, `./loom next` |
| Moment rules | each module's `rules/`, assembled into the jitr rules pack `.jitr/loom/` | the moment a boundary is hit: committing on main, writing to `game/` without claiming a task, editing ledger status by hand, filling human gate fields on someone's behalf… blocked or reminded on the spot |
| Status rules | `loom set` entry conditions and module hooks | at status transitions: missing fields, missing sections, open questions not cleared, human gate not passed |

So AGENTS.md is no longer a manual to memorize. Constraints for new capabilities are written as moment rules first (see [20-modules](20-modules.md)).

**The framework is a black box to Agents.** The engine doesn't live in the project, so Agents in a game project can't read it: they work from `./loom`'s output and `-h`, AGENTS.md, role definitions, the rules delivered to them, and `project/`. When they can't proceed, that's a gap in the framework — a **snag** (`SNAG-`): the Agent writes a handoff document for upstream (what it was doing, what it needs to know, which entry points it tried, the gap, how it should be filled, how to accept it), then stops and asks a human; the human decides whether to `./loom snag send` to open an issue upstream, and once upstream fixes it and `./loom upgrade` runs, it's set to `fixed`. Every block by `loom.sealed` is one more place the framework should fill.

**Context has a budget.** What one thing needs to read doesn't grow with the project: `./loom show TASK-x` inlines the original text of the ACs it covers and the spec slice of its thread, `./loom show <ID>#<section|entry>` takes just one block; the md files in `project/` that every session reads have a line budget (`loom.doc-budget`), and so does the generated AGENTS.md (`./loom check`).

## 8. Day to day

```bash
./loom next                       # who should do what next (human / ideation / production / playtest)
./loom new thread "<one sentence>"       # an idea
./loom show <ID>[#section|#entry]      # document + upstream/downstream; #spec, #AC-2 take just one block
./loom start <ID> [--as role] [--worktree]   # start work (for a task, adding --as claims it)
./loom finish <ID>                # merge (task → thread; thread → main, closing the thread)
./loom set <ID> key=value ...
./loom check
./loom report "<symptom>"            # bugs, small changes, infrastructure needs, problems you run into: always recorded as feedback first
./loom history <ID>               # timeline: ledger commits + code commits; human judgments marked [by hand] or [by proxy]
./loom order <ID> --as <role>     # take an order: role description, context, scope to write, model tier, token
./loom run                        # the driver: dispatch what Agents can do, stop when only human work is left
./loom open                       # the human's entry: a local page with the judgments waiting on you at the top
./loom checkpoint                 # session wrap-up: write the human's decisions from the conversation back into deliverables
./loom new snag "<gap>" --from <ID>  # the framework isn't enough: write a handoff document for upstream (the human decides on ./loom snag send)
```

The entry guide `./loom guide` (`/loom` in Claude Code): with no arguments it reports, with an idea it opens a thread, with an ID it moves it forward, and "production" lets Agents run autonomously until a human is needed.

## Independent of any specific harness

The only sources of content are roles (`agents/`) and guides (`skills/`) in modules: any harness that can run a shell and read AGENTS.md gets all of it with `./loom role` and `./loom guide`. `harnesses = [...]` in `loom.toml` then selects adapters that translate the same content into a harness's native format (core ships `claude`: `CLAUDE.md`, `.claude/agents/`, `.claude/skills/`). Hook-type capabilities all go to jitr (`jitr install <harness>`). Ledger commits automatically record the git user and harness, never relying on the Agent's own claim.

## Project memory

No memory store. The test: would this still hold for a different teammate, a different machine, a different harness? If so, it's a project fact and lands in an existing place: decisions go into ADRs, standing conventions into `project/tech-stack.md` or `project/AGENTS.project.md`, lessons useful only at particular moments into jitr rules; personal preferences that don't hold stay in personal harness memory. When an Agent writes harness memory, rule `loom.harness-memory` asks on the spot; adding or changing team-wide conventions needs human confirmation (`convention_by`, checked by `./loom finish`) — a personal preference mistaken for a project fact would add rules for the whole team.

## 9. Skeleton and modules

The game-making practice (weave) plus core has only: thread, task, build, decision, snag, two gates, six roles, one entry guide, one Claude adapter, a few moment rules. Every other capability — new tools, new roles, new deliverables, new gates, new rules — is a module: `.loom/modules/<name>/` (`./loom enable`) or `project/extensions/<name>/` (enabled by existing). `.loom/` belongs to upstream and is updated wholesale with `./loom upgrade`. See [20-modules](20-modules.md), [30-upgrade](30-upgrade.md).
