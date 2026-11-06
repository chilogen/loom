---
name: playtest-notes
description: Organize a human's scattered playtest notes (voice transcripts, chat logs, quick notes, screenshot notes) into the build's ## Playtest log, keeping people's own words. Arguments — BUILD ID, and the notes or a file path.
---
1. `./loom show <BUILD-ID>` to get the PQ list.
2. Read the raw notes the human provided.
3. Under the build's `## Playtest log`, add a `### playtester · date · setting` subsection for this playtest, writing in order:
   - Answer the PQs one by one, quoting people's own words; for PQs the record doesn't touch, write "not observed" and follow up with the human;
   - Ratings: fill in only when a human gives them; don't guess;
   - Observation: time + behavior + the person's own words;
   - Material: paths of screen recordings and screenshots.
4. Save the raw notes as-is to `pipeline/builds/raw/<BUILD-ID>-<playtester>.md` in the ledger for reference.
5. Once all sessions are organized, hand to `loom-playtest-analyst` (a new Agent session, given only the role and BUILD ID) to summarize the feedback (when set to `feedback`, the hook checks that every session answered all PQs).
