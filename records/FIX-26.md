---
id: FIX-26
title: playable-acceptance scenario_references does not recognize bold+ideographic-space Chinese scenario items
---
# FIX-26 playable-acceptance scenario_references does not recognize bold+ideographic-space Chinese scenario items: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-26 -->

## Changes <!-- @changes -->
- Documented canonical approved scenario format (- <reference>: <behavior>) with concrete examples in playable-acceptance AGENTS.snippet.md, README.md, and play-acceptor role instructions
- Added fail-fast scenario reference validation (unreadable bullets, empty, or duplicate references) with actionable example guidance on requirement:building and acceptance submit, while keeping canonical reference parsing
- Updated acceptance.py context() to list exact canonical scenario=<reference> keys under # Required Scenario References so play-acceptor never guesses

## Results <!-- @results -->
- 2026-11-29 ./scenarios/run passed 10/10 playable-acceptance and scenario contract tests including playable-acceptance-validates-scenario-refs-early
- 2026-11-29 Acceptance passed (`scenarios/run`, run by the program on landing)
