---
id: REQ-36
title: The framework repository stands on dev; loom-dev keeps only what is Loom's own
status: done
priority:
about: [practice, module, acceptance]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-34]
created: 2026-11-17
updated: 2026-11-17
depends_on: REQ-33
basis_scenarios: 9a058978ee6a8117
basis_design: b2da269a94b763bc
merged: main@4a21276ff4f4
---

# REQ-36 The framework repository stands on dev; loom-dev keeps only what is Loom's own

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Split out of REQ-34 on quantuzo's decision (REQ-34#Q-1).

Current state: this repository declares the requirement in its own project extension, loom-dev, which mixes what every software project needs with what only Loom needs.

Wanted: this repository uses the upstream dev released by REQ-33 for its requirements, with `scenarios/run` as its acceptance setting; loom-dev keeps only what is Loom's own. Day-to-day work here looks the same as today, and every protection it has today still holds.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-17 这是之前写了错误的设计的AGent对你的设计的评价，你看看，一定要小心不要完全听信它的，他经常容易看似合理的把事情做的不必要的复杂和防守，仅供参考 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 Three approved scenarios match loom-dev's acceptance wording, which dev words differently, so they fail once dev's verify runs here though the guarantee holds: requirement-to-done.py and defect-fixed-guarded.py expect 'scenario' in the refusal and 'All scenarios pass' in Results; acceptance-refusal-keeps-failure-details.py expects "scenarios didn't all pass" in the refusal and asserts 'All scenarios pass' is absent. dev says "acceptance didn't pass (`<cmd>`)" and 'Acceptance passed (`<cmd>`, …)'. Options: (a) change those assertions to what the guarantee is: the refusal carries the command's output, and Results names the command (scenarios/run or the fixture), e.g. 'All scenarios pass' → 'Acceptance passed', "scenarios didn't all pass" → (a): reword the three scenarios' wording assertions to the guarantee itself (refusal carries the command's output; Results names the command run), matching dev's actual wording. Decided by quantuzo.
- [x] Q-2 Both dev and loom-dev give AGENTS.base.md, and the engine (including the locked v0.0.13) refuses that ('more than one module gave AGENTS.base.md … One practice per project'), so ./loom sync dies once loom.toml enables dev. Approved lock-latest-version.py edits loom-dev's AGENTS.base.md, so loom-dev must keep it. Options: (a) engine rule 'a later module's introduction replaces an earlier one's' (or narrower: a project extension's replaces an upstream module's), landed in REQ-36; until ./loom upgrade cuts a version with it, ./loom sync/setup/check on main die under v0.0.13 (landing itself works, generated files assembled by the workspace engine). (b) the same engine rule landed and released first as its own requirement, then REQ-36 switches the config, as REQ-33 Design 6 did: no broken window. (c) no engine change: loom-dev's introduction moves to project/AGENTS.project.md and loom-dev drops AGENTS.base.md; changes approved lock-latest-version.py, so it needs re-approval. REQ-34's game-dev will hit the same refusal (dev + game-dev both give the introduction). → (a): drop the 'one module gives AGENTS.base.md' refusal; when several enabled modules give an introduction, a later one's continues after the earlier one's (same principle as roles continuing by name). Land in REQ-36; ./loom upgrade right after landing. Decided by quantuzo.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation. Starts after REQ-33 has landed and `./loom upgrade` has released a version containing dev.

**Invariant (as REQ-33): how work goes from wanted to landed is one module, dev; a kind of project adds configuration or a module that continues dev, never a second set of work items.**

1. **This repository enables dev with `verify = "scenarios/run"`; loom-dev declares no kind.** Why: two modules declaring the requirement is the duplication REQ-33 removes.
2. **loom-dev keeps only what dev can't say for every project**: Python scenarios run through `scenarios/run` and approved by humans, the defect's guarding-scenario gate, engine source rules, the release check. It continues dev's developer role and entry guide by name. Why: each protection this repository has today survives, and nothing Loom-specific leaks into dev.
3. **Existing requirements need no rewrite**: dev keeps loom-dev's anchors and field names (REQ-33), and dropped ones already carry `decided_by`.
4. **Approved scenarios keep their guarantees**; only the parts that assumed loom-dev declares the requirement or holds its settings move to dev.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written from the approved plan; awaiting approval of the files. New files go in scenarios/todo/; changed existing ones are listed with their exact before → after.

- framework-stands-on-dev.py: in the framework repository (scenarios/run replaced by a fixture), a requirement is refused done while scenarios/run fails and lands once it passes, with Results naming scenarios/run; a defect is refused fixed until a human approves its Guard section; `./loom modules` shows exactly core, dev and loom-dev enabled; AGENTS.md lists the requirement (REQ) under dev and no deliverable under loom-dev; `./loom role developer` and `./loom guide loom` contain every line of both dev's and loom-dev's text, and the role names `scenarios/run`.

Existing, guarantees unchanged:
- lib.py: `verify()` writes `[module.dev] verify = …` instead of `[module.loom-dev] verify = …`.
- dropped-branch-archived.py, dropped-workspace-archived.py: `loom("set", "REQ-1", "status=dropped", env=…)` → `loom("set", "REQ-1", "status=dropped", "decided_by=quantuzo", env=…)`.
- supersede-when-newer-done.py: `loom("set", "REQ-3", "status=dropped", env=…)` → `loom("set", "REQ-3", "status=dropped", "decided_by=quantuzo", env=…)`.
- stale-approvals-all-reappear.py: header only, `# Checks: project/extensions/loom-dev/module.toml gate "scenarios"…` → `# Checks: modules/dev/module.toml gate "scenarios"…`; no step changes.
- requirement-to-done.py (Q-1 (a)): refusal `"scenario"` → `"acceptance didn't pass (`false`)"`; Results `"All scenarios pass"` → `"Acceptance passed (`true`"`.
- defect-fixed-guarded.py (Q-1 (a)): refusal `"scenario"` → `"acceptance didn't pass (`false`)"`; Results `"All scenarios pass"` → `"Acceptance passed (`true`"`.
- acceptance-refusal-keeps-failure-details.py (Q-1 (a)): refusal `"scenarios didn't all pass"` → `"acceptance didn't pass (`python3 acceptance-output.py`)"`; absent from the record `"All scenarios pass"` → `"Acceptance passed"`. Its check that every line of the command's output is in the refusal is unchanged.

