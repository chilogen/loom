---
id: {{id}}
title: {{title}}
status: todo
from: {{from}}
lane: game
covers: []
depends_on: []
owner:
blocked_reason:
branch:
merged:
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

## Description <!-- @desc -->
<!-- What to do. Cite FR-n / AC-n from the thread's spec; fix tasks cite the BUILD-x#FB-n they bundle. -->

## Definition of done <!-- @done -->
- [ ]

## How to verify <!-- @verify -->
<!-- What command/action proves it's done. -->

## Progress <!-- @progress -->
<!-- Appended by the implementing Agent (./loom add <TASK> progress); when a session is interrupted, state how far it got and the next step. -->

## Approach and trade-offs <!-- @approach -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. Required before review. Normally nobody reads it; it's read when tracing back this code. -->

## Fixes <!-- @fixes -->
<!-- One line per FB for fix tasks (from feedback), required before review: ./loom add <TASK> fix fb=BUILD-x#FB-n repro="repro steps" cause="root cause" before="before the fix: failing test output" after="after the fix: the same test passing"
     First write a test that reproduces the failure, then fix it. -->
none

## Verification evidence <!-- @evidence -->
<!-- Commands, output summary, screenshot/recording paths. Required before review. -->

## Review log <!-- @review -->
<!-- Appended by the reviewing Agent (./loom add <TASK> review): pass/reject and why. -->
