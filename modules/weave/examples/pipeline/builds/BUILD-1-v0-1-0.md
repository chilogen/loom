---
id: BUILD-1
title: 0.1.0
status: triaged
from: [THREAD-1]
version: 0.1.0
commit: abc1234
owner: integrator
triaged_by: director
created: 2026-11-05
updated: 2026-11-05
---

# BUILD-1 0.1.0

## Get and run <!-- @run -->
Build artifact: `<release-url>/build-0.1.0/`. Press F1 after launching to open the debug panel.

## Includes <!-- @includes -->
- THREAD-1: TASK-1, TASK-2, TASK-3

## Change summary <!-- @changes -->
- Added dash parry

## Known issues <!-- @known-issues -->
- No parry-specific animation (out of scope)

## Playtest focus <!-- @focus -->
- THREAD-1 PQ-1: On which attempt was the first successful parry? What did the playtester say at the time?
- THREAD-1 PQ-2: Can the playtester tell "dodge succeeded" from "parry succeeded"?
- THREAD-1 PQ-3: Does the playtester actively seek parry opportunities?

## Automated tests <!-- @tests -->
`<test cmd>` → 148 passed, 0 failed

## Playtest log <!-- @sessions -->
### tester-a · 2026-11-05 · PC keyboard and mouse, 20 minutes, first contact
- PQ-1: Attempt 9. Before that said "I don't know when to press".
- PQ-2: Yes, "the ding tells me it worked".
- PQ-3: After a few successes, deliberately dashes into bullets.
- Ratings: fun 4 ("feels great after succeeding"), feel 4 ("the pause feels good"), clarity 2 ("didn't know the timing at first"), want to keep playing 4.
- 02:10 Dashed into bullets repeatedly and got hit, frowned.
- 05:40 First successful parry, "Oh!"
- 12:30 A bounced bullet passed through the wall, "Huh?"
- Material: recordings/BUILD-1-tester-a.mp4

## Feedback <!-- @feedback -->
- FB-1 [major] New players struggle with parry timing: first success only on attempt 9, first 5 minutes "I don't know when to press", clarity 2 (1 person) | suggestion: new thread — the 120ms window is a feel tuned in the prototype, changing the value directly would break it; more likely what's missing is a timing cue (PQ-1) → THREAD-2
- FB-2 [minor] Bounced bullets pass through walls (12:30, 1 person) | suggestion: to-fix — collision layer not updated after ownership switch, spec not met (AC-3) → to-fix (director), TASK-4

## Playtest conclusion <!-- @conclusion -->
- PQ-1: Attempt 9 (1 person), on the late side, see FB-1.
- PQ-2: Can tell them apart; the sound works.
- PQ-3: Seeks them out once learned.
