---
id: REQ-24
title: A defect found during work has its own deliverable
status: done
priority: high
about: [defect, gate]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-13
updated: 2026-11-14
basis_design: 8c86ae805cc08c3e
basis_scenarios: 8431e400b0b2bc28
merged: main@ffca1900f99a
---

# REQ-24 A defect found during work has its own deliverable

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13

Current state: the framework practice has only requirements (REQ). A defect found while doing something else, where the code doesn't do what a confirmed design or approved scenario already says, has nowhere to be posted, so it lives only in the conversation and is lost when the session ends. Its options today don't fit: fix it on the spot (no trace in the ledger, and a new guarding scenario still needs human approval anyway), open a REQ (two human gates to re-judge something already judged), or a SNAG (meant for a project stuck on the engine, handed upstream).

Wanted: a defect can be posted in one command, from any role and any session, without stopping for a human. It names the design section or scenario it violates and how to reproduce it; that pointer is what makes a design gate unnecessary, and it is also how to find which requirement caused it, since `git blame` can't find what a requirement forgot to change. If the design itself is unclear, it isn't a defect: it goes back to a requirement.

First instance: `outdated()` in `loomkit/ledger/gates.py` returns only the first gate whose basis changed. When a requirement's design and scenarios both change after approval, `./loom next human` shows only "Confirm design"; "Approve scenarios" appears only after the design is confirmed again. It violates the gate declarations in `project/extensions/loom-dev/module.toml` ("if the scenarios change later, this card shows up again"). Found 2026-11-13 while revising REQ-2. Its cause is an omission: `return g` was written when a transition had one gate, and REQ-1 added the second gate without changing it.

Order: after REQ-2 is done (quantuzo).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-13 不需要改吧，我记得，以后再说，反正也没有什么影响。这个现象是不是暴露出了另一个问题，我们只有REQ，没有FIX (quantuzo)
- 2026-11-13 但是问题是，之后需求多了，能找出来是那个需求造成的bug吗 (quantuzo)
- 2026-11-13 可以记一个FIX需求的需求吧哈哈，优先级也是高，等我们吧需求2实现完成后就做这个 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### A defect is a core deliverable; each practice adds how it's accepted

Under any practice there are times when the product doesn't do what a human already judged it should. That still holds when the practice is swapped, so it goes into core (`design/project.md` "Rules that hold on both sides exist only once"). How a fix is accepted differs: the framework uses executable scenarios, and a game is played. That part stays in each practice.

Kind `defect`, prefix `FIX`, declared in core:
- statuses `open → fixed`, and `dropped`;
- claiming records who (owner) while open, and doesn't change the status;
- sections "What's wrong" (`@wrong`) and "Guard" (`@guard`). Guard is what keeps it from coming back; each practice says what that is.

Posting is one command, with no order and no human: `./loom new defect "<what is wrong>" --set violates=<ID> --set repro="<command → what is seen, what was expected>" [--set at="<the exact clause: design/x.md#heading, FR-3, …>"]`. Posting while holding an order for something else doesn't touch that order's claim, and whoever posts doesn't have to fix it.

### The pointer is a deliverable a human has judged

`violates` must be the ID of a deliverable where at least one gate of its kind has all its fields filled, and none of its approvals is stale (the basis hasn't changed since). In the framework that's a requirement with a confirmed design; in a game it's a finalized thread. The engine already knows gates, bases and digests, so this rule needs no practice word. `at` is optional and only narrows the pointer down to one clause.

Otherwise creation is refused, and the refusal says: if no human judgment says what the product should do, it isn't a defect; open what your practice uses for new wants.

Why: the pointer replaces the design gate, because what the product should do has already been judged and nobody judges it again. It is also the trail to the cause: the deliverable that set the expectation, or one that later changed the code around it. `git blame` can't find a line someone forgot to change. A stale approval is refused because its judgment is being redone, and there's nothing settled yet to violate.

### Core's entry conditions

- `open` requires `violates` and `repro`.
- `fixed` requires `caused_by` and a non-empty Guard section. `caused_by` is the deliverable that caused it, or `unknown`; it is filled by the fixer, the one person who actually knows.
- `dropped` requires `decided_by`, filled only by a human (it joins core's `human_fields`). Turning down a reported violation of a human's judgment is itself a judgment.

If it turns out the judged thing itself is unclear, run `./loom new <the practice's want kind> "…" --from FIX-n`, then a human drops the defect.

### loom-dev: a defect is fixed when its guarding scenario is approved and all scenarios pass

Everything here attaches to core's kind, as modules already may:
- the Guard section lists the scenario files that guard it, new or extended, failing without the fix;
- gate "Approve guarding scenario" (field `scenario_by`, basis `@guard`, `open → fixed`). It can be approved while still open, and goes stale if the section changes. Scenarios stay human-approved acceptance criteria, but the human only judges "does this check what the cited requirement already says";
- hook `defect:fixed` → the existing `tools/verify.py`, so all scenarios must pass and the evidence is recorded;
- entries `said`, `thought`, `change`, `result` and `left` declared for defects, as for requirements;
- an inbox line for open defects nobody is on (→ loom-developer), plus the gate in the human group. What goes first is still set only by priority;
- text: one line in `AGENTS.base.md` (when code doesn't do what a confirmed design says, post a defect in one command, then continue what you were doing), a defect paragraph in `agents/developer.md` (write the guarding scenario first, show it to a human, fix, then `fixed`), a reconcile line, and "the requirement's or defect's" in `rules/loom-dev.scenario-human.md`.

### Engine: two generic points, no defect word

1. **Creating a deliverable is entering its first status.** Fields the kind's `required` lists for its first status (the template's `status:`) must come with `--set`. The `new:<kind>` hook also gets the `--set` fields (env `LOOM_SETS`, JSON). Both checks run before the file is written, because a ledger write still posts what was saved before a failure, so a refused creation must leave nothing.
2. **An entry declared on a kind brings its own section.** If the kind's template has no block for the entry's anchor, the deliverable or its work record gets a `## <label> <!-- @<anchor> -->` section, appended the first time it's written. Modules may already declare entries on another module's kind, and without this those entries can't be written. Only entries' sections are covered here; anything else a practice wants to add to another module's kind is REQ-25.

### Not in this requirement

- A fixed defect merging into main as one commit, like a done requirement, needs a practice to add `merge` to core's kind: REQ-25. Until then, a fix lands the way a small fix does today.
- The game practice turning its triaged to-fix feedback into core defects comes when game development starts, from real use.
- The first instance (`outdated()` in `loomkit/ledger/gates.py` returns only the first stale gate) is posted as FIX-1 once this is done, and fixed through it as the first real run.

### Where it lands

- **core**:
  - `module.toml`: `[[kinds]] defect` with `required = { open = ["violates", "repro"], fixed = ["caused_by"], dropped = ["decided_by"] }`, `required_sections = { fixed = ["@guard"] }`, `claim = { from = ["open"] }`; `"decided_by"` added to `human_fields`; hooks `new:defect` and `defect:fixed` → `tools/defect.py`;
  - `templates/defect.md`;
  - `tools/defect.py`: `new` checks `violates` is judged and `repro` is non-empty; `fixed` checks `caused_by` is an existing ID or `unknown`.
- **engine**: `loomkit/commands/new.py` (point 1); `loomkit/ledger/entries.py` `entry_add` and `loomkit/ledger/work.py` `work_doc` (point 2); `loom.py` exposes the gate helpers that `tools/defect.py` needs.
- **loom-dev**: `module.toml` (the gate, the hook, the entries, the inbox, the reconcile line) and the text files above, then `./loom sync`.
- **design**: `design/project.md` "core is the ledger's module" lists defects next to snags.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/defect-posted-in-one-command.sh: whoever finds the code violating a human's judgment posts a defect in one command, even mid-order; it waits unclaimed in the to-dos, not on a human, and the order at hand is untouched
- scenarios/todo/defect-points-at-a-judgment.sh: no pointer, no repro, a pointer to nothing, to something nobody judged or to a stale judgment is refused and nothing is posted; the refusal says it isn't a defect
- scenarios/todo/defect-any-practice.sh: defects come with core: in a game project, pointing at a finalized thread works and at an unapproved one is refused
- scenarios/todo/defect-fixed-guarded.sh: fixed only with a Guard section a human approved (again if it changed), a real caused_by, and all scenarios passing; the evidence is recorded by the program
- scenarios/todo/defect-dropped-by-human.sh: only a human drops a defect; a requirement can be derived from it, and the timeline says who

