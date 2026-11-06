---
title: Loom is being built from scratch — no migrations, no compatibility kept
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loom.py', 'loomkit/**', 'core/**', 'modules/**', 'migrations/**', 'CHANGELOG.md']
  content: ['compatib|old form|old format|old version|old one|alias|migrat|(?i)legacy|backward|deprecat|migrat|alias']
deliver:
  as: inject
topic: loom-dev.compat
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [migrations/0004-rename.py], content: "\"\"\"Migrate entries from the old format to the new one. Idempotent.\"\"\"\nimport sys\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/document.py], content: "        # compatibility with the old form: take blocks by heading\n        top, _, sub = name.partition('/')"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loom.py], content: "LOOP_ALIASES = {'l1': 'ideation'}  # legacy alias"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/entries.py], content: "def entry_add(doc, e, vals):\n    return vals"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/save.py], content: "# compatible with old saves"}
---
Loom is still being built from scratch, with no released versions and no existing data: format changes, command changes and renames go straight to the end state, updating templates, examples and docs at the same time; no migration scripts, no aliases, fallbacks to old forms or "keep compatible" branches, and no migration notes in the CHANGELOG. The migration convention returns once the first game project is onboarded onto Loom (this rule is deleted then).
