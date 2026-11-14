---
id: REQ-25
title: A module can extend a kind another module declares
status: done
priority: high
about: [kind, module, defect]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-24]
created: 2026-11-13
updated: 2026-11-14
basis_design: ac8ad369807ca029
basis_scenarios: 23ab57d26bc37f17
merged: main@c41bdc8f6aef
---

# REQ-25 A module can extend a kind another module declares

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13 (while designing REQ-24)

Current state: a kind belongs only to the module that declares it. Other modules can attach gates, hooks, inbox lines and entries to it (REQ-24 makes an entry bring its own section), but they can't add free-text sections, required fields or sections per status, a claim or a merge. So when core declares a kind every practice shares (the defect in REQ-24), a practice can't add what it alone needs, such as loom-dev's "a fixed defect merges into main as one commit".

Wanted: a practice can extend a kind declared by core or another module with what only it needs (sections, entry conditions, merge, claim), without copying the kind or making the declaring module know the practice.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-13 为什么是留待处理，而不是直接记一个需求 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### A practice adds to another module's kind with `[[extends]]`

```toml
[[extends]]
kind = "defect"
merge = { at = "fixed", into = "main" }
required = { fixed = ["…"] }
required_sections = { fixed = ["@…"] }
claim = { from = ["open"] }
```

- **Only adding.** `required` and `required_sections` are joined per status with what the kind already has. `merge` and `claim` can be set only when nothing has set them yet. If the declaring module or another extension already did, loading refuses and names both modules.
- **What a kind is can't be extended.** Statuses, terminal statuses, prefix, directory and template stay with the declaring module. An extension that names them, or names a status the kind doesn't have, is refused when loading.
- **Kinds that aren't enabled are ignored**, as entries already are.
- **After extending, the kind behaves as if it had been declared that way.** Entry conditions and `./loom check` see the joined requirements, and a `merge` added by an extension gives the kind a branch per deliverable and `./loom enter` (REQ-27).

Why: what a kind declares is what holds under every practice, and what one practice adds stays in that practice (`design/project.md` "core is the ledger's module"). Adding only keeps the declaring module's meaning intact. `merge` and `claim` can be set only once because two practices disagreeing about where a deliverable lands has no right answer.

### loom-dev uses it for defects

`[[extends]] kind = "defect"` with `merge = { at = "fixed", into = "main" }`. A fixed defect lands on main as one commit `[FIX-n] <title>` with the same pointers as a done requirement, and its branch is deleted. Until now a fix landed the way a small fix does (REQ-24 "Not in this requirement").

### Not in this requirement

- **Free-text sections** on another module's kind. Entries already bring their own sections (REQ-24), and no practice needs a free-text section on another's kind yet. Add it when one does.
- **The game practice's branching module** moving onto the engine's branches: undecided, left for when game development starts.

### Where it lands

- `loomkit/ledger/registry.py`: apply `[[extends]]` after all kinds are loaded, with the checks above.
- `project/extensions/loom-dev/module.toml`: the defect extension.
- How to write an extension: `core/docs/20-modules.md` and `./loom guide extend` describe `[[extends]]`.
- Then `./loom sync`.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/defect-fixed-lands-one-commit.sh: with loom-dev's extension a defect is entered on its own branch and fixed lands it as one commit "[FIX-n] <title>" on main, deleting the branch
- scenarios/todo/extends-adds-conditions.sh: any practice can add an entry condition to another module's kind; the game practice then refuses without the field and accepts with it
- scenarios/todo/extends-only-adds.sh: two extensions setting the same kind's merge are refused naming both; changing a kind's statuses or naming a status it doesn't have is refused

