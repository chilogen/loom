---
name: playtest-prep
description: Prepare a playtest session for a build — generate a playtest facilitation guide (observation checklist, non-leading questions, exit interview). Argument — BUILD ID.
---
1. `./loom show <BUILD-ID>`, reading `## Playtest focus` and `## Known issues`.
2. Using the output of `./loom guide playtest-prep session-guide.md` as the template, rewrite each PQ as an **observable behavior** in the observation checklist (e.g. "PQ-1 on which attempt was the first parry" → "count parry attempts, record the time of the first success and what they said"). Never write hints that suggest how to play.
3. Write the guide to `pipeline/builds/guides/<BUILD-ID>.md` in the ledger (`./loom ledger path` shows where the ledger is).
4. Tell the human where the guide is; after the playtest, organize the scattered notes per `./loom guide playtest-notes` (`/loom-playtest-notes` in Claude Code).
