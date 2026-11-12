---
id: TASK-0003
title: Debug tuning panel
status: done
from: [THREAD-0001]
lane: tool
covers: [AC-4]
depends_on: []
owner: implementer-2
blocked_reason:
branch: task/TASK-0003-tuning-panel
merged: thread/THREAD-0001-dash-parry@3c4d5e6
created: 2026-11-05
updated: 2026-11-05
---

# TASK-0003 Debug tuning panel

## Description <!-- @desc -->
A debug panel for changing THREAD-0001's tunable parameters at runtime, reusable for later threads.

## Definition of done <!-- @done -->
- [x] Implement and pass verification of the corresponding ACs

## How to verify <!-- @verify -->
See THREAD-0001 Spec · Acceptance criteria.

## Progress <!-- @progress -->
Done.

## Approach and trade-offs <!-- @approach -->
The panel reads and writes the config object directly, without keeping a separate copy: the four parameters taking effect live is the acceptance criterion. Saving parameters wasn't done; the spec didn't require it.

## Fixes <!-- @fixes -->
none

## Verification evidence <!-- @evidence -->
Screenshot docs/evidence/TASK-0003-panel.png; manually confirmed the four parameters take effect live

## Review log <!-- @review -->
reviewer: pass, 2026-11-05.
