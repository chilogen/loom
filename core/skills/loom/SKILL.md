---
name: loom
description: The single entry to Loom — see where things stand and who should do what next, then move it forward. The argument can be empty (report and give next steps), a capability need (grow a new capability for the project), an ID (move it forward), or whatever this project's practice adds after these.
---
First run `./loom next`, then branch by argument. Keep the conversation with the human short, in their language; what the human needs to decide always goes first.

**Hand to `loom-<role>`** with only the role and ID. Do not add coding constraints, thresholds or local rules. Follow the human’s harness, model and session choice for this task, and consult saved assignments if enabled before delegating. Check `./loom role <role>` first. Interactive roles stay here. Fresh sessions inherit no conversation history.

Prefer a native child when it fits, otherwise start the target in the project (see `./loom guide loom harnesses/codex.md` or `harnesses/antigravity.md`). Resume only the exact conversation for this project, work, role and harness. Only `resume-or-new` allows a fresh start if that conversation is missing. Report unavailable choices without substituting. If no delegation is possible, return the work to the human.

**Given a role and ID?** Take it directly with `./loom order <ID> --as <role>`, or continue your own order. Work in its `workspace`, prefix writes with `LOOM_ORDER=<token>` and follow the current deliverable. A new session grants no takeover rights.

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
