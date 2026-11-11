---
title: Write each constraint once — a rule if it has a trigger moment, else in md
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['AGENTS.md', '**/AGENTS.base.md', '**/AGENTS.snippet.md', '**/agents/*.md', '**/skills/**/SKILL.md', '**/rules/*.md', '.jitr/units/*.md']
deliver:
  as: inject
topic: loom-dev.rule-placement
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [core/agents/implementer.md], content: "Don't: commit on main"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [modules/playtest-kit/rules/playtest.naming.md], content: "---\ntitle: Level naming\n---"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/vision.md], content: "Design pillars"}
---
Placement judgment: constraints whose trigger moment can be named (which tool, which kind of path, which command, the end of a turn) are written as rules in modules' `rules/`, not restated in md; background needed only when doing one particular piece of work goes into the design sections or scenarios that piece points to, not into md files read every time; only what has no nameable trigger moment and must always be known goes into md. Role definitions and skills say "how to do it right the first time", not the "don'ts" the rules below already cover. When adding or changing a rule, use `grep` to find and delete synonymous sentences in md files.

The framework's own development rules are in `.jitr/units/`; rules for game projects are in each module's `rules/`; see the existing ones with `ls core/rules modules/*/rules`.
