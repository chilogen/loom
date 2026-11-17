---
id: REQ-33
title: A shared dev module declares the requirement for any project
---
# REQ-33 A shared dev module declares the requirement for any project: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-33 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: Scenario files written from the approved plan, one per item. Where the plan was open: scaffold = files init lays down except the ./loom launcher, its lock and generated dot directories (core's rules and extend guide mention Python, and rules are not in the planned list); 'refuses' is tied to verify by asserting its output appears in the refusal (Design 3 'failure refuses with the output'); 'no program checked it' is matched as 'no program' in Results; passing evidence is matched as the verify command in Results; dev's verify setting is [module.dev] verify in loom.toml; 'none set' means a fresh dev project sets nothing.
- 2026-11-17 developer: The release hook (landed.py) stays in loom-dev: cutting Loom versions is this repository's chore, not part of developing any project. dev declares no rules: loom-dev's rules are about Loom's engine and scenarios/, and Design 2 forbids that in dev. The Scenarios section keeps its scenarios/todo/ paths, as REQ-32 did, so the approved basis stays as approved; the files moved to scenarios/ with '# Approved: quantuzo' filled.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Added the upstream module modules/dev: the requirement kind, entries, both gates, the defect guard gate and defect landing, to-dos, developer role and entry guide, moved from loom-dev with nothing about Python or scenarios/; a requirement now needs decided_by (a human field) to be dropped; acceptance runs [module.dev] verify on done/fixed, refusing with its output, recording the command in Results when it passes and that no program checked it when unset. loom-dev is unchanged (this repository switches in REQ-36).
- A role of the same name in a later module now continues the earlier one (body appended, earlier frontmatter kept) in ./loom role, an order's role text and the harness role file; before, it was refused as a name conflict.
- ./loom modules: the legend line now starts with 'Legend:' instead of the enabled mark, so it no longer reads as an enabled module row.
- Human-approved amendment (Q-1 option (a), decided by quantuzo): in dev-drop-says-who, dev-speaks-to-any-project, dev-acceptance-is-a-setting and dev-only-project-lands-a-requirement the redundant setup lines git add -A / git commit -q -m first right after loom init were deleted, since init already commits; nothing else in the scenarios changed.
- The generated .claude/skills/loom-extend/SKILL.md now matches the edited core extend guide (role continuation note), as REQ-5 did; without it the framework fixtures found a dirty generated file and refused to land (13 scenarios failed in the first landing attempt).

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 Prepared unapproved scenario package; scenarios/run baseline: 1 pass, 3 expected failures on missing features or old default fixtures. Active approved scenarios unchanged. Syntax and review patch applicability checked; downstream paths beyond missing dependencies remain unverified.
- 2026-11-17 Each of the five scenario files run alone through scenarios/run on current code: all fail at the first step, loom init --practice dev, with "no practice 'dev'" — the expected reason, since dev does not exist yet. Later steps are not yet exercised.
- 2026-11-17 role-continues-by-name passes on its own through scenarios/run. dev-drop-says-who, dev-speaks-to-any-project, dev-acceptance-is-a-setting and dev-only-project-lands-a-requirement fail at their setup line git commit -m first right after loom init: init already commits everything ('nothing to commit'). Diagnostic copies outside the repository with only that line made --allow-empty all pass (after the modules legend fix). Logs under the session scratchpad req33-logs/.
- 2026-11-17 After the amendment each of the five scenarios passes on its own through scenarios/run.
- 2026-11-17 First full run at landing: 85 scenarios, 14 failed. 13 were the stale generated loom-extend SKILL.md, now fixed (done-one-commit rerun passes). engine-by-lock fails on unchanged main too in this environment, because TMPDIR is a symlink and init writes the resolved engine path into the lock; posted as FIX-20. It passes with TMPDIR resolved, so landing reruns the suite with TMPDIR resolved.
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

