---
title: Write each constraint once — a rule if it has a trigger moment, else in md
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['**/AGENTS.base.md', '**/AGENTS.snippet.md', 'project/AGENTS.project.md', '**/agents/*.md', '**/skills/**/SKILL.md', '**/rules/*.md']
deliver:
  as: inject
topic: loom.rule-placement
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [project/extensions/levels/agents/level-designer.md], content: "Don't: commit on main"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [project/extensions/levels/rules/levels.naming.md], content: "---\ntitle: Level naming\n---"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [project/AGENTS.project.md], content: "run tests before committing"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/vision.md], content: "Design pillars"}
---
Placement judgment: constraints whose trigger moment can be named (which tool, which kind of path, which command, the end of a turn) are written as rules in modules' `rules/`, not restated in md; rule-local numeric thresholds belong only in `rules/*.md` and module `[config]`, never in `module.toml` `summary` or `AGENTS.snippet.md`; background needed only when doing one particular thing goes into that thing's deliverable (`./loom show` pulls out the block needed), not into md files read every time; only what has no nameable trigger moment and must always be known goes into md. Role definitions and skills say "how to do it right the first time", not the "don'ts" the rules below already cover. When adding or changing a rule, use `grep` to find and delete synonymous sentences in md files.

Rules currently in place (generated from rule files by `./loom sync`):
- `loom.checkpoint`: After a turn about a deliverable, write the human's decisions back
- `loom.concept-names`: Use concept names in Markdown, not letter-plus-number codes
- `loom.conventions`: Team-wide conventions need human confirmation
- `loom.entries-cli`: Append numbered entries with ./loom add and set destinations with resolve
- `loom.gate-human`: Gate fields and snag handoffs only with a human's explicit go-ahead, naming who
- `loom.generated`: Generated files aren't edited by hand; change the source and run ./loom sync
- `loom.harness-memory`: Before writing personal memory, ask if it holds for teammates; if so, commit it
- `loom.ledger-cli`: Status, creation and gate fields go through loom; the snapshot isn't edited
- `loom.ledger-shell`: Don't edit deliverables in the ledger directly with the shell; use loom commands
- `loom.rule-placement`: Write each constraint once — a rule if it has a trigger moment, else in md
- `dev.trace-breaking-scan`: Scan repo-wide references for breaking changes in Trace
- `loom-dev.delivered-sources`: Project Agents can't read module docs — put what they need in generated sources
- `loom-dev.design-doc`: Design docs state only essential principles and why — structure, end state
- `loom-dev.engine-file-length`: The engine's Python files must not exceed 300 lines
- `loom-dev.engine-layers`: The engine has three layers importing downward — ledger, assembly, commands
- `loom-dev.engine-neutral`: The engine and core don't know specific game engines
- `loom-dev.from-scratch`: Loom is being built from scratch — no migrations, no compatibility kept
- `loom-dev.jitr-physical-pwd`: When the repo path is a symlink, switch PWD to the physical path before jitr
- `loom-dev.module-first`: Before adding files to the engine or core — new capabilities go into modules
- `loom-dev.named-imports`: Every name in the engine shows where it comes from — no import *
- `loom-dev.one-file-one-thing`: One file, one thing in the engine — the file name must say each command it holds
- `loom-dev.scenario-human`: Scenarios are human-approved acceptance criteria; changing one needs a human
- `loom-dev.wrap-up`: After changing the framework, wrap up — run the scenarios, leave no loose ends
- `python.max-500-lines`: Python files must not exceed 500 lines
