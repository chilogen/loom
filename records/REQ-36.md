---
id: REQ-36
title: The framework repository stands on dev; loom-dev keeps only what is Loom's own
---
# REQ-36 The framework repository stands on dev; loom-dev keeps only what is Loom's own: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-36 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: Scenario files written from the approved plan. 'Framework scenarios that drop a requirement' also covers dropped-workspace-archived.py (landed by FIX-14 after the plan was written), so it gets decided_by too. 'Any scenario that names loom-dev as the requirement's module' turned out to be only stale-approvals-all-reappear.py's Checks header; extension-ahead-of-engine.py appends a gate on an unknown kind to loom-dev's module.toml, which stays valid, and lock-latest-version.py edits loom-dev's AGENTS.base.md, which still exists. framework-stands-on-dev.py replaces scenarios/run with a fixture so the real suite never runs inside a scenario; it relies on the framework's own verify setting, not lib.verify(). 'loom-dev declares no kind' is checked where a human sees it (AGENTS.md lists Deliverables per module), not by parsing module.toml. dev already declares the defect's guard gate, so Design 2's 'loom-dev keeps the guarding-scenario gate' needs nothing from loom-dev; the scenario only checks the behavior. Existing files' '# Approved: quantuzo' left as is; the human re-approves through the gate.
- 2026-11-17 developer: Building started: loom.toml enables dev with [module.dev] verify = scenarios/run (last section, so lib.verify() replaces it); loom-dev's module.toml keeps only the release hook and a reconcile line for the # Approved: header; its kinds, entries, gates, to-dos, verify hook and template go (dev has them, guard gate included); its developer role and entry guide now hold only the Loom-specific text, appended to dev's by name. Stopped at Q-2: ./loom sync refuses two AGENTS.base.md (dev, loom-dev). Uncommitted in the workspace until Q-2 is answered.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- This repository enables dev with [module.dev] verify = scenarios/run; loom-dev no longer declares the requirement, its gates, entries, to-dos, template or verify hook, and keeps the release check, a reconcile line for the # Approved: header, the engine rules, and Loom-only text that continues dev's developer role, entry guide and introduction.
- Engine (Q-2 a): the refusal 'more than one module gave AGENTS.base.md … One practice per project' is gone; when several enabled modules give an introduction, a later one's continues after the earlier one's (core's only when no other gives one). design/project.md says so.
- Generated files reassembled with the workspace engine (python3 loom.py --root . sync); framework-stands-on-dev.py moved from scenarios/todo/ with its # Approved: quantuzo header.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 Individually: 14 directly relevant scenarios pass, then the 47 scenarios that use framework(), verify() or AGENTS.md pass; sync --check with the workspace engine is up to date.
- 2026-11-17 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

