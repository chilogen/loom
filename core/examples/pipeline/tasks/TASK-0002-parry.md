---
id: TASK-0002
title: Parry detection and bounce-back
status: done
from: [THREAD-0001]
lane: game
covers: [AC-2, AC-3]
depends_on: [TASK-0001]
owner: implementer-1
blocked_reason:
branch: task/TASK-0002-parry
merged: thread/THREAD-0001-dash-parry@2b3c4d5
created: 2026-11-05
updated: 2026-11-05
---

# TASK-0002 Parry detection and bounce-back

## Description <!-- @desc -->
Implement FR-2/3/4.

## Definition of done <!-- @done -->
- [x] Implement and pass verification of the corresponding ACs

## How to verify <!-- @verify -->
See THREAD-0001 Spec · Acceptance criteria.

## Progress <!-- @progress -->
Done. Blocked once along the way by "hit while dashing", continued after the human answered.

## Approach and trade-offs <!-- @approach -->
The judgment window counts frames rather than seconds: consistent with the prototype, so values from the tuning log can be used directly. A bounced bullet changes owner rather than spawning a new one, saving a change to the object pool.

## Fixes <!-- @fixes -->
none

## Verification evidence <!-- @evidence -->
`<test cmd> parry_window_test reflect_owner_test` → 20 passed

## Review log <!-- @review -->
reviewer: pass, 2026-11-05.
