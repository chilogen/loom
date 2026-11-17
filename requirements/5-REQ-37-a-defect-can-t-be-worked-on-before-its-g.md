---
id: REQ-37
title: A defect can't be worked on before its guarding scenario is approved
status: done
priority:
about: [defect, gate]
owner:
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-17
updated: 2026-11-17
basis_design: ed9dc3649407c705
basis_scenarios: b7711b01ad241d59
merged: main@2cea5f54d3f1
---

# REQ-37 A defect can't be worked on before its guarding scenario is approved

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Today a defect goes open → fixed / dropped, and the "Approve guarding scenario" gate sits on open → fixed. The engine looks at the approval only when the fix is finished, so an Agent can write the fix before any human approved what guards it — FIX-19 was fixed that way. Requirements don't have this problem: their two gates sit on wanted → building, so the step that starts the work is refused until a human has judged.

Wanted: a defect can't be worked on before its guarding scenario is approved. The human's direction: add a `fixing` status, so a defect goes open → fixing → fixed, with the guard gate on open → fixing.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->
- [x] Q-1 Principle 3 (an after-status is entered only from the gate's to-status, and not while the judgment is stale) is engine-wide, so it also closes wanted → Fold the engine-wide rule (a status after a gate is entered only through the gate's to status) into REQ-37. Decided by quantuzo.
- [x] Q-2 Principle 1 puts fixing in core's defect statuses. Confirm that, rather than letting a practice's [[extends]] add statuses (which REQ-25 ruled out: what a kind is stays with its declaring module)? → Yes: core declares fixing on the defect kind. Decided by quantuzo.
- [x] Q-3 Principle 4 keeps the same strength as requirements: the refused status=fixing step plus fixed only from fixing; nothing stops code edits in the workspace while open. Is that enough, or should landing also check something? → Enough: refusing status=fixing before the guard is approved, with fixed reachable only from fixing, is the guarantee (nothing reaches main unapproved); no extra landing check. Decided by quantuzo.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Status: draft, awaiting human confirmation.

Invariant: **a gate guards the moment work starts; the statuses after it are reached only through it.** Everything below follows from this.

1. **`fixing` is declared by core, on its defect kind.** What a kind is (its statuses) stays with the module that declares it (REQ-25); extensions add conditions, never statuses. "Someone is fixing it" holds under any practice, so it passes core's test; where a judgment sits, and whether `fixing` is mandatory, stays with the practice. Under core alone a defect may still go open → fixed directly.
2. **dev and loom-dev move the guard gate to open → fixing, with fixed after it** — exactly how the requirement gates sit on wanted → building with done after. The defect's acceptance (verify hook, landing on fixed) is unchanged.
3. **A gate's after-status is entered only from its to-status.** Today `after` only means "the gate fields must still be filled", so wanted → done and open → fixed can skip the moment the gate guards. The engine refuses entering an after-status from anywhere but the gate's to (or after) statuses, and refuses it while that judgment is stale. Engine-wide, since gates are engine words: it closes the same skip for requirements, and every existing `after` (thread production → done, asset approved → replaced) already reads this way.
4. **Taking the order is not refused while open.** Writing the guarding scenario and proving it fails is refining, done in the defect's own workspace, as writing design and scenarios is for a wanted requirement. "Work can't start" means what it means for requirements: the developer's first step of the fix is `status=fixing`, the engine refuses it until the guard is approved, and fixed is reachable only from fixing. The role text and template say so. Claiming stays possible in open and fixing (core's claim covers both), so an interrupted fix can be taken over.
5. **No ledger rewrite.** Open defects stay open; one whose guard was approved while open simply enters fixing next (its digest field is the same gate's). Fixed and dropped defects are terminal and untouched. In-flight defects move to the new rule only after this lands and the lock is upgraded.
6. **A guard change while fixing makes the card reappear and holds fixed until re-approved**, as a design change does while building — computed from the digest, not written as a status.
7. **dropped stays reachable from fixing**, by a human (decided_by): what was judged can turn out unclear at any point, as a requirement can be dropped from building.

Touched approved scenarios (the step open → fixed becomes open → fixing → fixed; what they guard is unchanged): defect-fixed-guarded, defect-fixed-lands-one-commit, dev-acceptance-is-a-setting, fixed-workspace-cleaned. Changing them needs a human's approval like a new scenario.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
New (fail today):
- defect-fixing-needs-approved-guard.py: the order is taken and the guard written while open; open → fixing is refused, naming scenario_by, until a human approves the guard, then goes through and keeps the owner
- defect-fixed-only-from-fixing.py: with the guard approved, open → fixed is refused, naming fixing; through fixing, fixed lands on main
- defect-guard-change-while-fixing.py: changing the Guard section while fixing brings the card back, and fixed is refused, naming the gate, until a human approves again
- defect-dropped-from-fixing.py: a defect that is fixing can't be dropped by an Agent; a human drops it and the timeline says who
- defect-core-only-skips-fixing.py: in a practice with no gate on defects, a defect may go open → fixed directly, or open → fixing → fixed
- after-status-only-through-gate.py: a requirement with both gates filled can't go wanted → done without building; while building, a changed design refuses done until a human confirms it again

Revised (open → fixing → fixed; what each guarantees is unchanged):
- defect-fixed-guarded.py: before, after approval the defect stayed open and was fixed straight from open, and the "needs scenario_by" refusal came from status=fixed → after, that refusal comes from status=fixing; once approved it enters fixing, the guard change and re-approval happen while fixing, and a failing acceptance leaves it fixing instead of open; all other refusals (no guard, no caused_by, unknown caused_by, failing scenarios) unchanged
- defect-fixed-lands-one-commit.py: before, approve → status=fixed → after, approve → status=fixing → status=fixed; the one-commit landing checks unchanged
- dev-acceptance-is-a-setting.py: before, the defect is approved and a failing verify refuses fixed with it still open → after, it enters fixing after approval, and a failing verify refuses fixed with it still fixing
- fixed-workspace-cleaned.py: before, approve → commit → status=fixed → after, approve → status=fixing → commit → status=fixed; the workspace-removal checks unchanged
- framework-stands-on-dev.py (approved in REQ-36, landed after these scenarios were approved): before, after approval the defect went open → fixed and the "needs scenario_by" refusal came from status=fixed → after, that refusal comes from status=fixing, and the defect goes fixing → fixed; the other checks unchanged

