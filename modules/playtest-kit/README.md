# playtest-kit — playtesting

What was played is the evidence: a judgment about one version says nothing about another. playtest-kit makes that hold on dev, and adds no step to any requirement.

| Capability | Content |
|---|---|
| Deliverable | `BUILD-`, a playable version of one commit on main (`builds/` in the ledger): building → ready → feedback ⟨triage gate⟩ → triaged; broken |
| Entries | `observation`: a playtest session, naming the commit actually played; `fb`: one feedback item, its destination a human's triage |
| Human gate | triage (`triage`): where each feedback item goes — a defect or a requirement derived from it, or ignore; changed feedback brings the card back |
| Conditions | `build:ready`: the commit is on main, and from then on can't change; `build:feedback`: every observation names the build's own commit |
| Release condition | `./loom release <version> [<commit>]` cuts only on a triaged build's commit, with its triage current and no critical feedback |
| Guides | `loom-playtest-prep` (a facilitation guide: observation checklist, **non-leading** questioning, exit interview); `loom-playtest-notes` (scattered notes into observations, the playtest log and feedback, keeping people's own words) |
| Template | `skills/playtest-prep/session-guide.md` (output by `./loom guide playtest-prep session-guide.md`) |

A build is made of a commit on main: `./loom new build "v0.1.0"`, then `./loom set BUILD-x commit=<commit on main> status=ready`.
