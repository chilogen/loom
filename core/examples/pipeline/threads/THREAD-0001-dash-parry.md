---
id: THREAD-0001
title: Dash parry: dash through the bullet curtain and bounce bullets back
status: done
from: []
owner: designer
approved_by: director
decided_by:
branch: thread/THREAD-0001-dash-parry
merged: main@abc1234
created: 2026-11-05
updated: 2026-11-05
---

# THREAD-0001 Dash parry: dash through the bullet curtain and bounce bullets back

## Core experience <!-- @experience -->
The player dashes through the bullet curtain at the last moment, and the bullets bounce back at the enemy — the thrill of "victory from danger".

## Hypotheses to validate <!-- @hypotheses -->
- Feel: dashing at the right moment to trigger a parry should let an ordinary player feel the thrill within 5 minutes, not frustration.
- Feedback: the pause, sound and bullet color change after a parry are enough for players to clearly know "I succeeded".

## Prototype <!-- @proto -->
A web Canvas greybox, one enemy firing a fan-shaped bullet curtain every 1.5s. No art, synthesized sounds. Unrelated to the production engine.

### How to run <!-- @proto.run -->
`cd prototypes/THREAD-0001-dash-parry && python3 -m http.server`, open index.html, F1 opens the debug panel.

### Tunable parameters <!-- @proto.params -->
| Parameter | Current value | Range | How to adjust |
|---|---|---|---|
| dash_distance | 4.0 m | 2–8 | debug panel |
| parry_window | 120 ms | 60–250 | debug panel |
| hitstop | 80 ms | 0–200 | debug panel |
| reflect_speed_mult | 1.5 | 1–3 | debug panel |

### Tuning log <!-- @proto.tuning -->
| Round | Date | Change | Human's feeling |
|---|---|---|---|
| 1 | 2026-11-05 | initial window=80ms | "too hard, one success in ten" |
| 2 | 2026-11-05 | window=150ms | "too easy, no tension" |
| 3 | 2026-11-05 | window=120ms, hitstop 0→80ms | "that's it! that pause is key" |
| 4 | 2026-11-05 | reflect_speed_mult 1.0→1.5 | "the bounce feels stronger. the dash has to be risky; failing should take full damage" |

### Findings <!-- @proto.findings -->
- hitstop is the key to the thrill, mattering more than the window size.
- A successful parry needs its own sound, or players can't tell a dodge from a parry.

## Spec <!-- @spec -->
### Experience goals <!-- @spec.goal -->
"Victory from danger": the player dashes through the bullet curtain at the last moment, with a brief pause and a distinct sound, and the bullets bounce back hard. (director's words: "that pause is key", "the dash has to be risky")

### Scope <!-- @spec.scope -->
- In scope: dash movement; parry detection and bounce-back; success feedback (hitstop, sound, bullet color change); debug tuning panel
- Out of scope: parry-specific animation; controller rumble; achievements

### Functional requirements <!-- @spec.fr -->
- FR-1: Pressing the dash key moves dash_distance along the input direction.
- FR-2: Touching an enemy bullet within parry_window after the dash starts parries it: the bullet reverses, speed × reflect_speed_mult, ownership becomes the player.
- FR-3: A successful parry triggers hitstop, the parry sound, and a bullet color change.
- FR-4: Touching a bullet outside the window hurts as usual (no damage reduction); getting hit during a dash interrupts the dash.

### Tunable parameters <!-- @spec.params -->
| Parameter | Default | Range | Source |
|---|---|---|---|
| dash_distance | 4.0 m | 2–8 | tuning round 4 |
| parry_window | 120 ms | 60–250 | tuning round 3 |
| hitstop | 80 ms | 0–200 | tuning round 3 |
| reflect_speed_mult | 1.5 | 1–3 | tuning round 4 |

### Acceptance criteria <!-- @spec.ac -->
- AC-1: Dash displacement error < 5%. Verification: automated test dash_distance_test.
- AC-2: Window boundary ±1 frame judged correctly. Verification: automated test parry_window_test.
- AC-3: Bounced bullets only damage enemies. Verification: automated test + manual check.
- AC-4: The four parameters can be changed in the runtime debug panel and take effect immediately. Verification: manual check.

### Playtest focus <!-- @spec.pq -->
- PQ-1: On which attempt was the first successful parry? What did the playtester say at the time?
- PQ-2: Can the playtester tell "dodge succeeded" from "parry succeeded"?
- PQ-3: Does the playtester actively seek parry opportunities?

### Asset needs <!-- @spec.assets -->
| Asset | Type | Spec | Notes |
|---|---|---|---|
| sfx_parry | sound | < 300ms, high and crisp | clearly distinct from the dodge sound |

### Technical constraints <!-- @spec.constraints -->
hitstop must not affect UI animation or the audio clock.

### Prototype content to carry over <!-- @spec.carryover -->
none (only the parameters carry over)

## Open questions <!-- @questions -->
- [x] Q-1 **Hit while dashing** (implementer-1, from TASK-0002): does getting hit during a dash interrupt the dash? → **interrupts**, consistent with the prototype (director, 2026-11-05)

## Log <!-- @log -->
| Date | Event | Decided by / reason |
|---|---|---|
| 2026-11-05 | feel established after prototype round 3, spec drafted | director: "for 10 minutes I kept wanting another go" |
| 2026-11-05 | finalized | director |
| 2026-11-05 | FR-4 added "getting hit during a dash interrupts the dash" | open question "Hit while dashing" / director |
| 2026-11-05 | thread closed, merged into main | integrator |
