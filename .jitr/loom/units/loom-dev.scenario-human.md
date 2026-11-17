---
title: Scenarios are human-approved acceptance criteria; changing one needs a human
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['scenarios/*.py', 'scenarios/todo/*.py']
deliver:
  as: inject
topic: loom-dev.scenario-human
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [scenarios/gate-by-hand.py], content: "# Scenario: finalization can only be approved by a human by hand\nfrom lib import *\nrefused(loom, 'set', 'THREAD-1', 'status=production')\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [scenarios/fresh-game.py], content: "loom('check')"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "def run(): pass"}
---
Scenarios are acceptance criteria humans have approved, and code is accepted against them. To add or change a scenario, first explain its content to a human (listed in the requirement's or defect's "Scenarios"/"Guard" section, which is the basis of its scenario gate), and once the human agrees, write their name in the `# Approved: ` header; when a scenario fails, change the code, not the scenario to suit the code.

Format: three header comment lines `# Scenario: ` (one behavior a human can understand), `# Checks: ` (which principle of which design it guards), `# Approved: `; the body is Python (standard library only), importing checked helpers from `scenarios/lib.py`. Run only through `scenarios/run [name…]`, which builds a fresh game repository and supplies `LOOM` (a temporary upstream committed from the workspace source), `GAME` and `EXAMPLE` (a copy of the example project). Direct execution refuses before any step. Use `loom`, `ex`, `git` or `sh` for commands; a non-zero exit stops the scenario and names its file, line, command and output. Use `refused(function, …)` for an expected refusal, and Python assertions for checks. Approved scenarios not yet implemented go in `scenarios/todo/` and move to `scenarios/` once implemented; sections list them by file name alone, and `scenarios/run` finds a name in either place. Assert only behavior humans can see (command output, exit codes, deliverable status), not the internal implementation.
