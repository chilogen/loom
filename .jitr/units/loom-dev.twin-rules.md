---
title: Rules copied in both framework and game repos — change one, sync the other
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['.jitr/units/loom-dev.concept-names.md', '.jitr/units/loom-dev.rule-placement.md', '.jitr/units/loom-dev.harness-memory.md', 'core/rules/loom.concept-names.md', 'core/rules/loom.rule-placement.md', 'core/rules/loom.harness-memory.md']
deliver:
  as: inject
topic: loom-dev.twin-rules
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [core/rules/loom.concept-names.md], content: "Exempt: deliverable IDs"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [core/rules/loom.sealed.md], content: "block reading .loom/"}
---
This rule has two copies: the framework repository's `.jitr/units/loom-dev.<name>.md` and `core/rules/loom.<name>.md` for game repositories. The judgment logic and examples changed in one; sync the other now; the two differ only in paths and wording, for different readers.
