---
id: REQ-24
title: A defect found during work has its own deliverable
status: wanted
priority: high
about: [defect, gate]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-13
updated: 2026-11-13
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
### A defect is the practice's second deliverable, and it points at a judgment already made

Kind `defect`, prefix `FIX`, declared in loom-dev, not core: the game practice has its own problem reports, so "does it still hold with another practice" fails. Statuses `open → fixed`, and `dropped`. Claiming records who (owner) while open, as with a requirement.

Posting is one command, with no order and no human: `./loom new defect "<what is wrong>" --set violates=<pointer> --set repro="<command → what is seen, what was expected>"`. Posting while holding an order for something else doesn't touch that order's claim, and whoever posts doesn't have to fix it.

`violates` must resolve to exactly one thing a human has already judged:
- `design/<file>.md#<heading>`: a heading that exists in that design file;
- `scenarios/<name>.sh`: an implemented scenario whose `# Approved:` line is filled (not `scenarios/todo/`);
- `REQ-<n>`: a requirement whose design is confirmed (`design_by` filled).

Otherwise creation is refused, and the refusal says: if no confirmed design or approved scenario says what the code should do, it isn't a defect; open a requirement.

Why: the pointer is what replaces the design gate, because what the code should do has already been judged and nobody judges it again. It is also the trail to the cause: the requirement that confirmed that design, or one that later changed the code around it. `git blame` can't find a line someone forgot to change.

### Fixing it takes one human glance, at the guarding scenario

A defect can enter `fixed` only when all four hold:
- its Scenarios section lists a guarding scenario (new, or an extended existing one) that fails without the fix;
- a human approved that section: gate "Approve guarding scenario", field `scenario_by`, basis `@scenarios`. It can be approved while still open, and it goes stale if the section changes;
- `caused_by` is filled: the `REQ-<n>` or `FIX-<n>` that caused it, or `unknown`;
- all scenarios pass (the same verify hook as `requirement:done`, which records the evidence).

A fixed defect merges into main as one commit `[FIX-n] <title>`, like a done requirement.

Dropping needs a human (`decided_by`), because turning down a reported violation of a judged design is itself a judgment. If it turns out the design is what's unclear, run `./loom new requirement "…" --from FIX-n`, then a human drops the defect.

Why: scenarios are human-approved acceptance criteria, and that doesn't bend for defects. Here the human only judges "does this scenario check what the cited design already says", which is much smaller than judging a requirement's design and scenarios. `caused_by` answers "which requirement caused it" at the moment someone actually knows, which is when it gets fixed.

### Engine: creating a deliverable is entering its first status

This is generic, and the engine learns no defect word:
- the fields the kind's `required` lists for its first status (the template's `status:`) must come with `./loom new … --set`;
- the `new:<kind>` hook also receives the `--set` fields (env `LOOM_SETS`, JSON), so a module can check them.

Both happen before the file is written, so a refused creation leaves nothing in the ledger. (A ledger write still posts what was saved before a failure, so a check after writing would come too late.) Sections are still written after creation and checked by `./loom check`, as today.

Why: the moment of posting is exactly when the pointer must exist. A defect posted first and refused later is the loose end this requirement removes.

### Where agents learn it

- loom-dev `AGENTS.base.md`, one line: when code doesn't do what a confirmed design or approved scenario says, post a defect in one command, then continue what you were doing.
- `agents/developer.md`: on a defect order, write the guarding scenario first (failing), show it to a human, fix, then `fixed`.
- `./loom next`: open defects nobody is on get their own dev-group line, and the gate shows in the human group. What goes first is still set only by priority.
- The loom-dev `reconcile` gets a line, `rules/loom-dev.scenario-human.md` says "the requirement's or defect's Scenarios section", and `design/project.md` "The framework development practice is the framework repository's own extension" gets one bullet on defects.

### Not in this requirement

The first instance (`outdated()` in `loomkit/ledger/gates.py` returns only the first stale gate) is posted as FIX-1 once this is done, and fixed through it as the first real run.

### Where it lands (for the implementer)

- `project/extensions/loom-dev/module.toml`:
  - `[[kinds]] defect`: `required = { open = ["violates", "repro"], fixed = ["caused_by", "scenario_by"], dropped = ["decided_by"] }`, `required_sections = { fixed = ["@scenarios"] }`, `claim = { from = ["open"], log = "thought" }`, `merge = { at = "fixed", into = "main" }`;
  - `said`, `thought`, `change`, `result` and `left` entries copied with `kind = "defect"`;
  - the gate;
  - two `[[inbox]]` (open with nobody on it, `role = "developer"`; open and claimed);
  - hooks `new:defect` and `defect:fixed` → `tools/defect.py`, and `defect:fixed` → `tools/verify.py`;
  - `human_fields = ["decided_by"]`;
  - a reconcile line.
- New `templates/defect.md`, with sections What's wrong, Said, Scenarios, Thoughts, Changes, Results, Left undone.
- New `tools/defect.py`: `new` checks `violates` and `repro` from `LOOM_SETS`; `fixed` checks that `caused_by` is an existing ID or `unknown`.
- `loomkit/commands/new.py`: the two engine points above.
- The text changes listed under "Where agents learn it", then `./loom sync`.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

