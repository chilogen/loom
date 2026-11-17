---
title: Project Agents can't read module docs — put what they need in generated sources
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['core/docs/**', 'modules/*/docs/**', 'modules/*/README.md']
deliver:
  as: inject
topic: loom-dev.delivered-sources
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/release-assets/README.md], content: "./loom assets push before committing"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/asset-pipeline/agents/asset-producer.md], content: "./loom show first"}
---
This file's readers are framework developers. The engine doesn't live in the project, so Agents in the project can't read it; they only see: the generated AGENTS.md (sourced from the practice's `AGENTS.base.md` and each module's `AGENTS.snippet.md`), roles (`*/agents/`), guides (`*/skills/`), rules (`*/rules/`), command output and errors, and `loom set` entry conditions. If what you just wrote is something Agents must know to do their work, writing it only here doesn't count as landing it; land it in one of the channels above now.
