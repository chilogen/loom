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

## Fixes <!-- @fixes -->
<!-- One line per FB for fix tasks (from feedback), required before review: ./loom add <TASK> fix fb=BUILD-x#FB-n repro="repro steps" cause="root cause" before="before the fix: failing test output" after="after the fix: the same test passing"
     First write a test that reproduces the failure, then fix it. One commit per FB: [TASK-x] FB-n <description>; after a review sends it back, git commit --fixup <that commit>. -->
none

## Verification evidence <!-- @evidence -->
<!-- Commands, output summary, screenshot/recording paths. Required before review. -->

## Review log <!-- @review -->
<!-- Appended by the reviewing Agent (./loom add <TASK> review): pass/reject and why. -->
