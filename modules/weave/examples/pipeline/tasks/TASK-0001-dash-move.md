---
id: TASK-0001
title: Dash movement
status: done
from: [THREAD-0001]
lane: game
covers: [AC-1]
depends_on: []
owner: implementer-1
blocked_reason:
branch: task/TASK-0001-dash-move
merged: thread/THREAD-0001-dash-parry@1a2b3c4
created: 2026-11-05
updated: 2026-11-05
---

# TASK-0001 Dash movement

## Description <!-- @desc -->
Implement FR-1.

## Definition of done <!-- @done -->
- [x] Implement and pass verification of the corresponding ACs

## How to verify <!-- @verify -->
See THREAD-0001 Spec · Acceptance criteria.

## Progress <!-- @progress -->
Done.

## Approach and trade-offs <!-- @approach -->
Displacement uses a fixed distance rather than a fixed duration: the spec's default is a distance, so the feel holds when the frame rate fluctuates. Tried a physics impulse; the distance was uncontrollable on hitting walls, so dropped.

## Fixes <!-- @fixes -->
none

## Verification evidence <!-- @evidence -->
`<test cmd> dash_distance_test` → 12 passed

## Review log <!-- @review -->
reviewer: pass, 2026-11-05.
