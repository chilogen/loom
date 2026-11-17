---
name: playtest-notes
description: Organize a human's scattered playtest notes (voice transcripts, chat logs, quick notes, screenshot notes) into the build's observations, playtest log and feedback, keeping people's own words. Arguments — BUILD ID, and the notes or a file path.
---
1. `./loom show <BUILD-ID> focus`: its commit (in the overview) and its Playtest focus.
2. Read the raw notes the human provided, and ask which commit was actually played if the notes don't say.
3. One observation per session, naming that commit: `./loom add <BUILD-ID> observation commit=<commit> by=<playtester> text="<what they did and said>"`. A session played on another commit belongs to that commit's build, not this one.
4. Under `## Playtest log`, add a `### playtester · date · setting` subsection for the details, in order: each focus question answered with people's own words ("not observed" where the notes don't touch it, then ask the human); ratings only when a human gives them; time + behavior + their words; paths of recordings and screenshots.
5. Each problem or wish becomes one feedback item: `./loom add <BUILD-ID> fb severity=critical|major|minor text="…"`. Only categorize, never rewrite meaning.
6. Where each item goes is the human's triage, not yours: once the build is set to `feedback`, the triage card waits for them (`./loom next human`). A defect or requirement is derived from an item only on their decision (`LOOM_GATE_BY=<human> ./loom new defect|requirement "…" --from <BUILD-ID>#FB-n`).
