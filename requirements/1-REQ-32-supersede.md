---
id: REQ-32
title: A requirement can supersede another: the old one stays done, and defects are pointed at the new one
status: building
priority: high
about: [ledger, requirement, defect, judgment]
owner:
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-30]
created: 2026-11-16
updated: 2026-11-16
basis_design: bb60d8e16ed6035d
basis_scenarios: 1c1d57fa2ad777ba
---

# REQ-32 A requirement can supersede another: the old one stays done, and defects are pointed at the new one

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-16 (while discussing REQ-30's design)

Current state: a requirement can point at others in two ways. `from` says what it derives from; `depends_on` says what it waits for, and holds it back until that one is done. There is no way to say that a later requirement takes an earlier one's place. When a landed feature is later removed or replaced, the old requirement stays done with nothing showing that its judgment no longer stands, and a defect can still be opened against it.

Wanted: a third relation, written on the new requirement and pointing at the one it replaces. The old requirement stays done, because it was. Once the new one is done, looking at the old one shows what replaced it, and a new defect against the old one is refused and pointed at the new one. It means the whole requirement is replaced; changing part of an earlier requirement stays `from`.


Deciding what a replacement supersedes starts from the code being taken out, and today that means reading git by hand. Wanted as well: one loom command that, given paths in the repository, lists the deliverables that landed changes there, each with its current status and whether it has been superseded. It lists candidates; which of them are replaced stays a human's call.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-16 需求之间是要有关联的，包括衍生需求，替代需求，依赖需求，现在我看已经有depends_on字段了 (quantuzo)
- 2026-11-16 好的开一个小需求，优先级定位高，我们可以先做它 (quantuzo)
- 2026-11-16 还有一个问题是，怎么找到所有需要被取代的需求呢 (quantuzo)
- 2026-11-16 需求32很小，我感觉可以在需求32里直接做到loom新命令 (quantuzo)
- 2026-11-16 这个命令不需要提供文件行范围吗 (quantuzo)
- 2026-11-16 好的，加上这一点我认为设计就没有问题了，替我通过吧，然后执行场景生成 (quantuzo)
- 2026-11-16 Agent填不了是指不提供loom命令吗？实际上，大多数情况下都是和AI交互，让AI帮忙确认，就像我刚刚让你确认需求一样，这个才是AI Native (quantuzo)
- 2026-11-16 新缺陷指向被取代的需求被拒绝感觉也多想了，刚刚已经有一个设计说明，很可能废弃的是需求中的一部分设定 (quantuzo)
- 2026-11-16 好的，现在设计和场景我都同意了，推进到执行落地前，我将在另一个session落地 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### Superseding is a third relation, written on the newer one

A deliverable can say `supersedes: <ID>…`: it overrides what one or more earlier deliverables said, in whole or in part. It is a ledger word beside `from` and `depends_on`, added to the list in `design/engine-words.md`, and like them it holds for any kind and is written only on the later deliverable. The earlier one's file and status are never touched: it stays done, because it was.

`from` says the later one grew out of the earlier one, and the earlier one can be read on its own. `supersedes` says something the earlier one says no longer holds, so whoever reads the earlier one has to read the later one too.

Why: the ledger doesn't rewrite what happened. The other two relations already point backwards from the later deliverable and let the engine compute the forward direction, and a third relation with a different shape would be a second way to do the same thing.

### It takes effect when the newer one is done, and is computed

An earlier deliverable is superseded by every deliverable that names it and is in its kind's done status. Nothing records this on the earlier one. Before the newer one is done, what the earlier one says still stands; if the newer one is dropped, it never took effect and there is nothing to undo. Several deliverables can each supersede a part of the same one.

Why: until the replacement lands, the product still does what the earlier judgment says. What can be computed isn't written, so a dropped replacement leaves no stale mark behind.

### Only what is done can be superseded, and a human decides it

`supersedes` can name only deliverables in their kind's done status. It is a human's judgment, filled the same way as priority: by the human, or by an Agent on their behalf naming who decided.

Why: superseding withdraws something a human judged, which is itself a judgment. Something not yet done has nothing standing to withdraw; its own design is changed and confirmed again, or a human drops it.

### A superseded deliverable says so, and nothing else about it changes

Wherever the earlier deliverable is shown with its chains, it shows every deliverable that superseded it. That is the whole behavior: its status, and whether a defect can cite it, stay as they were.

Why: the reader needs to know where to look next, and that is all the engine can know. Usually only part of the earlier deliverable is withdrawn, and the rest still stands and can still be cited.

### Which part is superseded is the newer design's text

There is no field for how much of the earlier deliverable is withdrawn. The newer deliverable's design says it, and a human confirms that design. Taking the replaced product out of main is the newer deliverable's own work, accepted like any other.

Why: saying which sentences of an earlier design still hold is prose about that design, and a field can't carry it.

### Finding what landed in a path is a loom command: `./loom trace <path>…`

Given files or directories, it lists every deliverable that landed a change there on main, oldest first: ID, kind's status, title, and what superseded it if anything. The deliverable is read from the pointer each commit on main carries (`Loom-Id`), not from its title. Commits that touched the paths but carry no pointer are listed as such, not left out. It reads only main's committed history and the ledger, and writes nothing.

A path can carry a line range, `<path>:<start>-<end>`, counted in the file as it is on main now. The answer is then every deliverable that shaped those lines over their history, not only the last one to change them. A range applies to text files; files with no stable lines (scenes, binary assets) are traced by path.

It lists candidates and stops there. Whether each one is superseded, in whole or in part (`supersedes`), built upon (`from`), or only passed through the same file is the human's judgment when confirming the newer design.

Why a command: the code's history says which deliverable changed a path, and the ledger says where that deliverable stands now; the answer needs both, and joining the two histories is the engine's job (`design/two-histories.md`). Why from the code and not from `from` or `about`: one commit per deliverable on main is a fact the engine wrote itself, while the relations are filled by hand and can be missing. Why a line range: what gets taken out is often one function in a file many deliverables passed through, and by file alone most candidates are noise. Why the lines' whole history: the deliverable that introduced a piece of code is as much a candidate as the one that last edited it. Why it doesn't choose: a path shared by ten deliverables says nothing about which of them the replacement withdraws.

### Not verified

- A file that was renamed keeps its earlier history under the old path; whether `trace` should follow renames, and what that costs on directories, hasn't been tried.
- Following a line range through history compares content commit by commit; how slow that is on a long history hasn't been measured.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/supersede-when-newer-done.py: superseding takes effect only when the newer requirement is done; the earlier one then shows every requirement that superseded it, its record and status stay as they were and a defect can still cite it; a dropped replacement never takes effect
- scenarios/todo/supersede-by-human-of-done.py: `supersedes` is a human's judgment, filled by proxy only when naming who decided, and it can name only a deliverable that exists and is done
- scenarios/todo/trace-lists-what-landed.py: `./loom trace` lists what landed in the given paths or line range on main, oldest first, with status and what superseded each; unpointed commits are shown, unlanded work isn't, and nothing is written

