# playtest-kit — playtest toolkit

Let people who don't know development facilitate an effective playtest, and let AI organize casual notes into the build's `## Playtest log`.

| Capability | Content |
|---|---|
| Guide `loom-playtest-prep` | generate a playtest facilitation guide from the build: opening remarks, observation checklist, **non-leading** questioning, exit interview questions |
| Guide `loom-playtest-notes` | organize voice transcripts, chat logs and scattered notes into one playtest log in the build, keeping people's own words |
| hook `build:feedback` | refuses entering feedback if any playtest session didn't answer all PQs |
| Template | `skills/playtest-prep/session-guide.md` facilitation guide template (output by `./loom guide playtest-prep session-guide.md`; the Claude adapter also generates it into `.claude/skills/loom-playtest-prep/`) |
