---
id: REQ-55
title: Support advisory rule level envelope and prevent local rule thresholds from leaking into global AGENTS.md
---
# REQ-55 Support advisory rule level envelope and prevent local rule thresholds from leaking into global AGENTS.md: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-55 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- loomkit/assembly/sync.py: omit pure jitr-rule modules from AGENTS.md by default and support boolean agents_md override in module.toml; core/skills/loom/SKILL.md & core/AGENTS.base.md: forbid extra coding constraints/thresholds when dispatching a role; core/skills/extend/SKILL.md, core/docs/20-modules.md, core/rules/loom.rule-placement.md: document agents_md and keep rule-local numeric thresholds out of summary/AGENTS.snippet.md

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-13 scenarios/run rule-only-modules-stay-out-of-agents-md dispatch-guide-forbids-extra-constraints passed (2 scenarios in 1.9s); loomkit/assembly/sync.py is 187 lines (<= 300)
- 2026-12-14 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

