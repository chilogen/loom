---
title: Team-wide conventions need human confirmation
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ["project/AGENTS.project.md", "project/extensions/*/rules/**"]
deliver:
  as: inject
topic: loom.conventions
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [project/AGENTS.project.md], content: "run the formatter before committing"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [project/extensions/levels/rules/levels.naming.md], content: "---\ntitle: Level naming\n---"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/vision.md], content: "Design pillars"}
---
This file is a team-wide convention binding every teammate and every Agent. A personal preference mistaken for a project convention adds one more rule for the whole team, so adding or changing conventions needs human confirmation: first explain the change and why to a human, and once they agree, `LOOM_GATE_BY=<human> ./loom set <the ID at hand> convention_by=<human>`. `./loom finish` won't merge unconfirmed conventions.
