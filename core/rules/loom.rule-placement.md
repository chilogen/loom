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
{{rule_titles}}
