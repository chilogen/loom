---
title: Game-repo Agents can't read core/docs — put what they need in generated sources
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['core/docs/**', 'modules/*/README.md']
deliver:
  as: inject
topic: loom-dev.delivered-sources
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [core/docs/40-branches.md], content: "./loom finish before committing"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [core/agents/implementer.md], content: "./loom show first"}
---
This file's readers are framework developers. Agents in game repositories don't read `.loom/`; they only see: the generated AGENTS.md (sourced from `core/AGENTS.base.md` and `*/AGENTS.snippet.md`), roles (`*/agents/`), guides (`*/skills/`), rules (`*/rules/`), command output and errors, and `loom set` entry conditions. If what you just wrote is something Agents must know to do their work, writing it only here doesn't count as landing it; land it in one of the channels above now.
