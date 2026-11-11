---
name: loom
description: The single entry to Loom — see where things stand and who should do what next, then move it forward. The argument can be empty (report and give next steps; for a new project, start the getting-started conversation), an idea (open a new thread), a problem or small change (record it as feedback), a capability need (grow a new capability for the project), an ID (move it forward), playtest notes (organize them into the build), or "triage" / "production".
---
First run `./loom next`, then branch by argument. Keep the conversation with the human short, in their language; what the human needs to decide always goes first.

"Hand to `loom-<role>`" = open a new Agent session with only the role and ID: if the harness has sub-Agents, dispatch one; otherwise open a new session; failing both, hand it to a human. The new session's first step is taking the order: `./loom order <ID> --as <role>` outputs the role description, context, the scope to write and a token (taking an order is claiming); after that, each of its write commands carries `LOOM_ORDER=<token>`.

## Getting off the ground (`./loom next` has "getting off the ground")
The human only says what game this is, what they want and where it runs; you write the files, and the human confirms.
1. Ask one thing at a time, and write into `project/vision.md` in the human's own words: one sentence (what the player is doing), the feel wanted, target players, reference works (what to take from each, what not to), what it won't do. You propose at most 3 design pillars from these words, written in after the human confirms.
2. Tech stack: propose 2–3 options for the platform the human named (engine / language, what to prototype with, trade-offs) with your suggestion, written as `./loom new decision "Engine and platform"`, for the human to decide (`decided_by` is a human gate field). Once decided, write `project/tech-stack.md` (choices, directories, commands, conventions), and put the dependency install and full test commands into `[module.branching] prepare` / `verify` in `loom.toml`.
3. `loom.toml`: ask the human for the game's own repository URL and the asset repository (release-assets), and confirm before changing remotes. Then `./loom setup`.
4. Ask the human which gameplay they most want to validate first, and open the first thread per "An idea".

## No arguments: report
1. `./loom next` and `./loom check`.
2. Report: **what waits on you** (gates, open questions, each with your suggestion; `./loom next human --json` gives the original text of each judgment's basis and what each option leads to) → a sentence or two of progress per loop → risks (blocked, check errors) → suggested next steps.

## An idea: open a thread
1. Read `project/vision.md`. `./loom new thread "<one sentence>"` (add `--from BUILD-xxxx#FB-n` when it comes from feedback).
2. Talk with the human and write down `## Core experience` and `## Hypotheses to validate` in **the human's own words**, without inventing for them; ask if unclear.
3. Add the risks you see (especially conflicts with the design pillars) and a suggested prototype approach, then ask the human: prototype now? Yes → go to "Drive" below.

## A capability need: grow a new capability
What the human wants is a way of working ("I want to manage levels", "I want an art review step", "run performance tests on every build"), not a game feature: follow `./loom guide extend` (`/loom-extend` in Claude Code), and when done show the human how to use it and the result of its first run.

## A problem or small change: record it as feedback
The human reported a bug or asked in passing for a small change or infrastructure change: what a human asks for in person is triaged on the spot. Judge the destination by the criteria `./loom report` outputs, and ask the human if you can't tell:
`./loom report "<symptom>" --said-by <human> --suggest to-fix|"new thread"|ignore [--build <the build the human was playing>]`. to-fix items are bundled into tasks by planning; for a new thread, ask the human to state the core experience in their own words. Don't change the code directly.

## An ID: move it forward
- thread in `sketch` / `prototype` / `review`: done in the current session per `./loom role designer` (prototyping needs live interaction with the human, so it isn't handed to another session). When the human says "this is it", draft the spec. The finalization gate has two paths settling the same judgment: the human clicks an option on the `./loom open` page (the ledger records "by hand"); or the human says "approved" in conversation and you post it by proxy with `LOOM_GATE_BY=<human> ./loom set THREAD-xxxx status=production approved_by=<human>` (the ledger records "by proxy"). An approval only holds for the spec at the time: if the spec changes later, this card reappears in `./loom next human`, and until approved again neither it nor its tasks move into production.
- thread in `production`, tasks, builds: handled as "production".
- A build in `ready` with playtest notes from a human: handled as "playtest notes"; in `feedback`: handled as "triage".

## Production: drive autonomously until a human is needed
The project has a launch command configured (`[run] command` in `loom.toml`): `./loom run`. It's a program that dispatches orders one by one per `./loom next`, stopping and listing what's left when only human work remains; it doesn't live in this conversation, so it works the same if the human closes the conversation or runs it on another machine. Report what it lists to the human.

No launch command configured: loop yourself until there's nothing to move forward:
1. `./loom next production`.
2. "Finalized, tasks not yet split" / "N to-fix items not bundled" → hand to `loom-planner` (give only the THREAD ID, or say "bundle to-fix").
3. "Claimable tasks" → hand each task to one `loom-implementer` (independent and parallel, giving only the TASK ID and the implementer's name); "suspected interrupted" → likewise hand to one, with a new name, saying it's a takeover.
4. "Awaiting review" → hand to `loom-reviewer` (must not be the task's implementer).
5. "Thread can be closed" / "never in a build" / "building" / "build failed" → hand to `loom-integrator`.
6. Production to-dos of enabled modules (such as assets) → hand to the corresponding module's role (see AGENTS.md).
When stopping, report: what was completed, which build came out (the human can go play it), which problems are waiting on the human.

## Playtest notes
Hand to `loom-playtest-analyst` (BUILD ID + the raw notes or their path), then move on to "triage" when done.

## Triage (human present)
A build in `feedback`, or "Problem reports awaiting your triage" in `./loom next human`.
1. `./loom show BUILD-xxxx` and present the feedback awaiting triage one by one: symptom, occurrences, severity, suggested destination and reason. One at a time, waiting for the human to decide.
2. Every FB's destination is the human's decision; state who decided before the command (the script writes the destination at the end of that line; don't write it by hand):
   - To fix → `LOOM_GATE_BY=<human> ./loom resolve BUILD-xxxx#FB-n to-fix` (bundled into a task after planning);
   - New thread → `LOOM_GATE_BY=<human> ./loom new thread "<one sentence>" --from BUILD-xxxx#FB-n`, leaving the core experience for the human to write;
   - Won't handle → `LOOM_GATE_BY=<human> ./loom resolve BUILD-xxxx#FB-n "ignore: <the human's reason>"`.
3. A build in `feedback` with everything handled: ask the human to click "Triage done" on the `./loom open` page, or after the human says so, post it by proxy with `LOOM_GATE_BY=<human> ./loom set BUILD-xxxx status=triaged triaged_by=<human>`. If the human thinks this build can be a release: `./loom release <version> BUILD-xxxx`.

## Wrapping up
`./loom checkpoint`, and follow its list to write the decisions the human made in this conversation back into deliverables.
