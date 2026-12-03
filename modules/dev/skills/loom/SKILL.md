---
name: loom
description: Development — something you want done (open a requirement), a requirement's ID (move it forward).
---
## Something you want done: open a requirement
First search the shared ledger with `./loom about <words…>` and inspect its ranked, explained candidates for the same thing. If none is the same work, `./loom new requirement "<one sentence: what's wanted>" --set about=<concept>,<concept>`, write the current state and what's wanted into "Wanted", and record the human's own words with `./loom add <ID> said text="…" by=<human>`. What goes first is set by humans; don't fill it in for them.

Refining it here in conversation (its design, its scenarios): `./loom enter <ID>` first: it prints the requirement's workspace (its own worktree, on its own branch). Write its files there, not in the checkout you're standing in.

## A requirement's ID: move it forward
Work per `./loom role developer`: take the order (`./loom order <ID> --as developer`), trace the existing files it touches (`./loom trace <paths>` → its Trace section, then `traced=yes`), write the design and the scenarios, stopping after each to show a human; the human confirms on the `./loom open` page, or says it in conversation and you post it by proxy. With both in place and the trace done it goes to building, and it reaches done only when the project's acceptance passes.

## Dropping a requirement
Only a human decides it: `LOOM_GATE_BY=<human> ./loom set <ID> status=dropped decided_by=<human>`.
