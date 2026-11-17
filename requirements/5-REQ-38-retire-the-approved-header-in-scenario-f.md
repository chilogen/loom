---
id: REQ-38
title: Retire the # Approved: header in scenario files
status: done
priority:
about: []
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
basis_design: 2c2872ed22a93524
basis_scenarios: 13790be958423909
merged: main@3eb7df7000bc
---

# REQ-38 Retire the # Approved: header in scenario files

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Every scenario file carries a `# Approved: <name>` header that a person or Agent copies in by hand once a human approves it. Nothing reads or checks it: REQ-34 left 26 of them blank on landing and nobody noticed, and 29 are blank on main now (plus one "awaiting human confirmation" and one `# Proposed:` variant). Who approved a scenario, and which version, is already in the ledger: the Scenarios / Guard section names the file, and scenarios_by / scenario_by with the basis digests record who approved which text.

Wanted: the header is gone — from every scenario file and from every rule, reconcile line and guide that asks for it — so approval is recorded in one place only. The repository keeps no duplicate and no compatibility path for it.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation.

Principle (the human's, standing): the repository keeps no duplicates and no compatibility. A fact lives in one place; retiring a concept removes it entirely.

1. **Approval lives only in the ledger.** The deliverable whose Scenarios or Guard section names the file by file name, its scenarios_by / scenario_by, and the basis digest of that section. A judgment binds the text it saw there; a hand-copied name in the file binds nothing and is never checked, so it can only drift.
2. **Finding who approved a scenario file is the existing commands, nothing new.** `./loom trace scenarios/<name>.py` lists the deliverables that landed changes to it; `./loom show <ID>` shows the section naming it and who approved it. A change approved outside a section (e.g. a resolved entry, as in FIX-14) is in that deliverable's record. No new command or field: that would be the duplicate again in another form.
3. **What goes, all at once, in this requirement:**
   - the `# Approved:` line in every file under `scenarios/` (and the one `# Proposed:` variant, the same concept under another name);
   - in `loom-dev.scenario-human.md`: "write their name in the `# Approved:` header" and the third header line in Format — approval is the gate, nothing is written into the file;
   - loom-dev's `reconcile` in module.toml (its only line is this one; dev's reconcile already says where an approval goes);
   - the regenerated `.jitr/loom/units/loom-dev.scenario-human.md` via `./loom sync`.
   The wrap-up rule, roles, guides, AGENTS.base.md and `.claude/` don't mention the header; nothing to change there. `records/` keep their mentions: they are history of what was done, not instructions.
4. **No compatibility.** Nothing tolerates or strips the line at run time. Whichever lands second, this or work in flight that adds scenario files (REQ-35's scenarios/todo/), removes the line from those files on rebase.
5. **`# Scenario:` and `# Checks:` stay.** They aren't in the ledger: they describe what the file is (the behavior it guards, the design principle it checks), change with the file, and `scenarios/run` prints them when a scenario fails. The section's one sentence per scenario is the approved text at approval time; the header is the file's own current statement — not the same fact.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Planned: no new scenario. The change removes a comment line nothing reads and rule text that asks for it; there is no behavior a human could see change, and the principle forbids asserting the header is absent. Acceptance is the existing suite passing in full (`scenarios/run`) with the line removed from every file — every scenario still runs as before, and `failed-step-names-itself.py` / `scenarios-listed-by-name.py` already write probe scenarios with only the two remaining headers.

