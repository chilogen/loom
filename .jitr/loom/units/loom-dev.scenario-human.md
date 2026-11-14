---
title: Scenarios are human-approved acceptance criteria; changing one needs a human
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['scenarios/*.sh', 'scenarios/todo/*.sh']
deliver:
  as: inject
topic: loom-dev.scenario-human
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [scenarios/gate-by-hand.sh], content: "# Scenario: finalization can only be approved by a human by hand\n./loom set THREAD-1 status=production && exit 1\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [scenarios/fresh-game.sh], content: "./loom check || true"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "def run(): pass"}
---
Scenarios are acceptance criteria humans have approved, and code is accepted against them. To add or change a scenario, first explain its content to a human (listed in the requirement's or defect's "Scenarios"/"Guard" section, which is the basis of its scenario gate), and once the human agrees, write their name in the `# Approved: ` header; when a scenario fails, change the code, not the scenario to suit the code.

Format: three header comment lines `# Scenario: ` (one behavior a human can understand), `# Checks: ` (which principle of which design it guards), `# Approved: `; the body is shell run in a game repository fresh from `loom init`, with `$LOOM` (the framework repository: a temporary upstream committed from the workspace source), `$GAME` and `$EXAMPLE` (a copy of the example project) available, functions for building scenarios in `scenarios/lib`, and a non-zero exit code meaning failure. Approved scenarios not yet implemented go in `scenarios/todo/` and move to `scenarios/` once implemented. Assert only behavior humans can see (command output, exit codes, deliverable status), not the internal implementation.
