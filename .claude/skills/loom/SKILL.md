---
name: loom
description: The single entry to Loom — see where things stand and who should do what next, then move it forward. The argument can be empty (report and give next steps), a capability need (grow a new capability for the project), an ID (move it forward), or whatever this project's practice adds after these. Development — something you want done (open a requirement), a requirement's ID (move it forward). In the Loom framework repository, design docs go in design/ and scenarios are Python run through scenarios/run.
---
First run `./loom next`, then branch by argument. Keep the conversation with the human short, in their language; what the human needs to decide always goes first.

"Hand to `loom-<role>`" = open a new Agent session with only the role and ID — do not attach or restate extra coding constraints, numeric thresholds, or local rule details in the dispatch prompt (the worker gets its role and scope from `./loom order`, its task context from the deliverable, and local rules from jitr at the moment of acting): if the harness has sub-Agents, dispatch one; otherwise open a new session; failing both, hand it to a human. The new session's first step is taking the order: `./loom order <ID> --as <role>` outputs the role description, context, the scope to write, a token (taking an order is claiming) and, for work that has a branch of its own, the `workspace` Loom prepared for it; after that it continues in that workspace (files, commits and `./loom` all there), and each of its write commands carries `LOOM_ORDER=<token>`.

## No arguments: report
1. `./loom next` and `./loom check`.
2. Report: **what waits on you** (gates, open questions, each with your suggestion; `./loom next human --json` gives the original text of each judgment's basis and what each option leads to) → a sentence or two of progress per loop → risks (blocked, check errors) → suggested next steps.

## A capability need: grow a new capability
What the human wants is a way of working ("I want to manage levels", "I want an art review step", "run performance tests on every build"), not a product feature: follow `./loom guide extend` (`/loom-extend` in Claude Code), and when done show the human how to use it and the result of its first run.

## An ID: move it forward
`./loom show <ID>` to see how far it has got. If it's waiting on a human judgment (it's in `./loom next human`): explain the judgment card to the human; the human clicks an option on the `./loom open` page (the ledger records "by hand"), or says it in conversation and you post it by proxy with `LOOM_GATE_BY=<human> ./loom set <ID> …` (the ledger records "by proxy"). An approval only holds for the content seen at the time; if it changes later, this card reappears. Everything else goes to the role written for its group in `./loom next`.

## Wrapping up
`./loom checkpoint`, and follow its list to write the decisions the human made in this conversation back into deliverables.

## Priority and duplicate checks
What goes first is set by humans: once a human says so, `LOOM_GATE_BY=<human> ./loom set <ID> priority=high|mid|low`, and `./loom next` sorts by it. Before writing a new deliverable, search the shared ledger with `./loom about <words…>` to see ranked, explained candidates for the same thing; when creating, state its strongest concepts with `--set about=<concept>,<concept>`.

## Replacing landed behavior
`./loom trace <path>…` lists deliverables that changed those paths on main, oldest first, with their current status and what superseded them. Use `<path>:<start>-<end>` for the whole history of a text file's current main lines. Commits without a `Loom-Id` pointer appear too. The command reads committed main history and the ledger without posting anything.

When the human decides that a newer deliverable withdraws all or part of earlier completed ones, `LOOM_GATE_BY=<human> ./loom set <new-ID> supersedes=<old-ID>,<old-ID>`. Explain which part in the newer design. The relation takes effect when the newer deliverable reaches its kind's done status; the earlier record and status stay as they were, and defects can still cite it. `./loom show` and the page's chains show the completed replacements. Path history supplies candidates; the human decides what is superseded.

## Something you want done: open a requirement
First search the shared ledger with `./loom about <words…>` and inspect its ranked, explained candidates for the same thing. If none is the same work, `./loom new requirement "<one sentence: what's wanted>" --set about=<concept>,<concept>`, write the current state and what's wanted into "Wanted", and record the human's own words with `./loom add <ID> said text="…" by=<human>`. What goes first is set by humans; don't fill it in for them.

Refining it here in conversation (its design, its scenarios): `./loom enter <ID>` first: it prints the requirement's workspace (its own worktree, on its own branch). Write its files there, not in the checkout you're standing in.

## A requirement's ID: move it forward
Work per `./loom role developer`: take the order (`./loom order <ID> --as developer`), record the mechanical blast radius in its Trace section (`./loom trace <paths>` for historical deliverables plus a repo-wide reference scan across production code, tests, and config/script/asset files for any breaking change, then `traced=yes`), and write the Design (core architecture, contracts, and user-facing/system entrypoints — not an exhaustive file list) and Scenarios, stopping after each to show a human; the human confirms on the `./loom open` page, or says it in conversation and you post it by proxy. With both in place and the trace done it goes to building, and it reaches done only when the project's acceptance passes.

## Dropping a requirement
Only a human decides it: `LOOM_GATE_BY=<human> ./loom set <ID> status=dropped decided_by=<human>`.

## In the Loom framework repository
A requirement's design doc goes in `design/` and its scenario files in `scenarios/todo/` (listed in its Scenarios section by file name alone), both written in the requirement's workspace. It can reach done only when all scenarios pass: `scenarios/run`, run once on landing.

## Scenario contract

The active provider is `loom-dev`. Record approval in the ledger using `file-name` references. Draft artifacts live at `scenarios/todo/` in the workspace; preserve approval by `draft-to-active` into `scenarios/`. Run `scenarios/run` for acceptance. On main, keep `active-only` scenario artifacts.
