---
id: {{id}}
title: {{title}}
status: open
from: {{from}}
direction:
reported_by:
loom_version: {{version}}
sent_to:
issue_url:
source_key:
send_phase:
dispatched_at:
remote_updated_at:
terminal_issue_url:
outcome_url:
fixed_version:
fixed_commit:
verified:
resolved_by:
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

<!-- Snag = a gap in the framework: an Agent can't proceed with only ./loom commands and their hints, AGENTS.md, role definitions and the rules delivered to it,
     had to read the engine's source to learn the truth. This document is a complete handoff to upstream Loom:
     Upstream Agents must be able to act on it alone, so describe the situation clearly and don't write guessed implementations. -->

## What I was doing <!-- @doing -->
<!-- Role, the deliverable ID at hand, the step to complete. -->

## What I need to know <!-- @need -->
<!-- One concrete question, such as "which branch does a workspace grow from and land on", "how to write [[entries]] in module.toml". -->

## Entry points already tried <!-- @tried -->
<!-- One by one: the command run or file read → what came of it (key output excerpted verbatim). -->

## Gap <!-- @gap -->
<!-- Why the entry points above aren't enough: no command / a command but -h doesn't say / the error doesn't point the way / the hint says A but it's actually B / the docs are only in the engine's repository. -->

## How the framework should fill it <!-- @proposal -->
<!-- Described from the user's side: the expected command, arguments, hint text, place in the rules or deliverables. Not the implementation. -->

## Acceptance <!-- @accept -->
<!-- After the framework is fixed and this project runs ./loom upgrade, how to prove the same scenario no longer needs reading the engine's source. -->

## Resolution evidence <!-- @resolution -->
<!-- Written by ./loom upgrade after it follows duplicate outcomes and verifies the fixing commit and release. A human still judges Acceptance. -->

## How I got past it at the time <!-- @workaround -->
<!-- The answer or workaround the human gave; if you didn't get past it, write "still blocked". -->
