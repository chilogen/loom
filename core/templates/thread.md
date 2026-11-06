---
id: {{id}}
title: {{title}}
status: sketch
from: {{from}}
owner:
approved_by:
decided_by:
branch:
merged:
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

<!-- One thread = the full record of a feature from idea to closing the thread. How far down it's written is how far the thread has got:
     sketch idea → prototype → review spec awaiting finalization ⟨finalization gate⟩ → production → done thread closed (merged into main) -->

## Core experience <!-- @experience -->
<!-- Human: what should the player feel? One or two sentences, in your own words. Agents don't invent this section for the human. -->

## Hypotheses to validate <!-- @hypotheses -->
<!-- Each should be answerable by the prototype. For small changes that need no prototype, write "no prototype needed" and the reason, then draft the spec directly. -->
- Hypothesis one:

## Prototype <!-- @proto -->
<!-- Prototype code is in prototypes/{{id}}-*/, disposable and allowed to be messy, but it must run with one command and every parameter must be tunable. -->
### How to run <!-- @proto.run -->

### Tunable parameters <!-- @proto.params -->
| Parameter | Current value | Range | How to adjust |
|---|---|---|---|

### Tuning log <!-- @proto.tuning -->
<!-- One line per round, appended and never deleted (./loom add <THREAD> tuning). Record the human's feelings in their own words. -->
| Round | Date | Change | Human's feeling |
|---|---|---|---|

### Findings <!-- @proto.findings -->

## Spec <!-- @spec -->
<!-- Drafted by the Agent after the human says "this is it" in the prototype; this section is what the finalization gate approves. Production recognizes only this section. -->
### Experience goals <!-- @spec.goal -->
<!-- Anchored in the human's own words from the prototype. -->

### Scope <!-- @spec.scope -->
- In scope:
- Out of scope:

### Functional requirements <!-- @spec.fr -->
<!-- - FR-n: describe behavior, not implementation (./loom add <THREAD> fr auto-numbers). -->

### Tunable parameters <!-- @spec.params -->
<!-- Defaults come from the prototype tuning log (noting the round). Production must not change defaults on its own. -->
| Parameter | Default | Range | Source |
|---|---|---|---|

### Acceptance criteria <!-- @spec.ac -->
<!-- - AC-n: each states how it's verified (automated test or manual check). -->

### Playtest focus <!-- @spec.pq -->
<!-- - PQ-n: observational questions to answer during playtests, not leading the playtester. -->

### Asset needs <!-- @spec.assets -->
| Asset | Type | Spec | Notes |
|---|---|---|---|

### Technical constraints <!-- @spec.constraints -->
<!-- Performance budget, platform limits, ADRs to follow. -->

### Prototype content to carry over <!-- @spec.carryover -->
<!-- Explicitly list the prototype code/data allowed to carry over; anything not listed doesn't carry over. -->
none

## Open questions <!-- @questions -->
<!-- Append with ./loom add <THREAD> question; after answering, ./loom resolve <THREAD>#Q-n "answer". -->
none

## Log <!-- @log -->
<!-- Notes on gate decisions, spec changes and stage transitions, appended and never deleted (./loom add <THREAD> log). -->
| Date | Event | Decided by / reason |
|---|---|---|
